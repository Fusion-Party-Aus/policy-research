"""Reconcile SA2 denominators and test geographic allocation independently."""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'data/raw'
BBOX = (144.47, -37.78, 144.83, -37.50)
COHORT = {'Melton (Vic.)': 'established', 'Melton South': 'established',
          'Melton West': 'established', 'Brookfield (Vic.)': 'established',
          'Strathtulloh': 'contemporary', 'Cobblebank': 'contemporary',
          'Weir Views': 'contemporary', 'Thornhill Park': 'contemporary'}


def assign(points, polygons, fields):
    joined = points.sjoin(polygons[[*fields, 'geometry']], how='left', predicate='within')
    return pd.DataFrame(joined.loc[~joined.index.duplicated()].drop(
        columns=['geometry', 'index_right']))


def main():
    sa1 = gpd.read_file(RAW / 'sa1/SA1_2021_AUST_GDA2020.shp').to_crs(4326)
    sa1 = sa1[['SA1_CODE21', 'SA2_CODE21', 'geometry']].rename(
        columns={'SA1_CODE21': 'sa1', 'SA2_CODE21': 'sa2'})
    near = sa1.cx[BBOX[0]:BBOX[2], BBOX[1]:BBOX[3]]
    sa1 = sa1[sa1.sa2.isin(near.sa2)].copy()
    sal = gpd.read_file(RAW / 'sal/SAL_2021_AUST_GDA2020.shp', bbox=BBOX).to_crs(4326)
    sal = sal[sal.SAL_NAME21.isin(COHORT)].rename(columns={'SAL_NAME21': 'locality'})
    reps = sa1.set_geometry(sa1.representative_point())
    lga = gpd.read_file(RAW / 'melton_lga.json').to_crs(4326).geometry.iloc[0]
    sa1['in_lga'] = reps.within(lga)
    sa1['study_locality'] = assign(reps, sal, ['locality']).locality
    raw = pd.read_csv(RAW / 'addresses.csv', low_memory=False)
    raw = raw[raw.property_status.eq('A') & raw.lon.notna() & raw.lat.notna()].copy()
    address = gpd.GeoDataFrame(raw, geometry=gpd.points_from_xy(raw.lon, raw.lat), crs=4326)
    zones = gpd.read_file(RAW / 'melton_zones.json').to_crs(4326)
    raw['zone'] = assign(address, zones, ['zone_code']).zone_code
    raw['sa1'] = assign(address, sa1, ['sa1']).sa1
    raw['study_locality'] = assign(address.drop(columns='locality'), sal, ['locality']).locality
    raw['recent'] = pd.to_datetime(raw.pfi_created, errors='coerce', utc=True).dt.year.ge(2021)
    keep = ~raw.zone.fillna('').str.startswith(('C', 'IN', 'PUZ', 'SUZ', 'ACZ')) & raw.sa1.notna()
    eligible = raw[keep].copy()
    sa1 = sa1.set_index('sa1')
    sa1['addresses'] = eligible.groupby('sa1').size().reindex(sa1.index, fill_value=0)
    sa1['recent'] = eligible.groupby('sa1').recent.sum().reindex(sa1.index, fill_value=0)
    census = pd.read_csv(RAW / '2021Census_G01_VIC_SA1.csv',
                         usecols=['SA1_CODE_2021', 'Tot_P_P'], dtype={'SA1_CODE_2021': str})
    sa1['census'] = sa1.index.map(census.set_index('SA1_CODE_2021').Tot_P_P).fillna(0)
    erp = pd.read_excel(RAW / 'erp_sa2.xlsx', sheet_name='Table 1', header=None)
    # Raw table explicitly labels the years in row 5.
    cols = {int(x): i for i, x in enumerate(erp.iloc[4]) if isinstance(x, (int, float))
            and pd.notna(x) and 2000 <= x <= 2030}
    if 2025 not in cols:
        raise ValueError('Could not identify explicit 2025 column')
    erp['sa2'] = pd.to_numeric(erp.iloc[:, erp.iloc[5].tolist().index('SA2 code')], errors='coerce').astype('Int64').astype(str)
    erp = erp.drop_duplicates('sa2').set_index('sa2')
    for year in (2021, 2025):
        sa1['erp' + str(year)] = pd.to_numeric(sa1.sa2.map(erp[cols[year]]), errors='coerce')
    if sa1.loc[sa1.study_locality.notna(), 'erp2025'].isna().any():
        raise ValueError('A study SA1 has no SA2 ERP match')
    subset = sa1.loc[sa1.in_lga].copy()
    subset['mass_A'] = subset.census * (subset.erp2025 / subset.erp2021).clip(.5, 4)
    totals = subset.groupby('sa2')[['census', 'addresses']].transform('sum')
    subset['mass_B'] = subset.erp2025 * subset.addresses / totals.addresses.replace(0, np.nan)
    historical = subset.erp2025 * subset.census / totals.census.replace(0, np.nan)
    subset['mass_C'] = (historical + subset.mass_B) / 2
    for label, multiplier in [('D', .5), ('E', 1.5)]:
        mass = subset.addresses + (multiplier - 1) * subset.recent
        subset['mass_' + label] = subset.erp2025 * mass / mass.groupby(subset.sa2).transform('sum')
    selected = eligible[eligible.sa1.isin(subset[subset.study_locality.notna()].index)].copy()
    legacy = pd.read_csv(ROOT / 'outputs/address_access.csv')
    if len(legacy) != len(selected):
        raise ValueError(f'Expected {len(legacy)} address rows, obtained {len(selected)}')
    selected['suburb'] = selected.sa1.map(subset.study_locality).str.replace(' (Vic.)', '', regex=False).str.upper()
    selected['era'] = selected.sa1.map(subset.study_locality).map(COHORT)
    for name in 'ABCDE':
        selected['w' + name] = selected.sa1.map(subset['mass_' + name]) / selected.sa1.map(subset.addresses)
    for df in [selected, legacy]:
        df['pair'] = df.groupby(['lon', 'lat', 'suburb']).cumcount()
    selected = selected.merge(legacy, on=['lon', 'lat', 'suburb', 'pair', 'era'],
                              suffixes=('', '_archive'), validate='one_to_one')
    weights_match = {key: bool(np.allclose(selected[key], selected[key + '_archive']))
                     for key in ['w' + m for m in 'ABCDE']}
    # Address creation date is a proxy. Test within-SA1 date weights, and change
    # group assignment by majority recent addresses in each SA1.
    selected['date_cohort'] = np.where(
        selected.sa1.map(subset.recent / subset.addresses) >= .5, 'mostly_recent', 'mostly_earlier')
    valid_sal = selected.study_locality.isin(COHORT)
    selected['point_cohort'] = selected.study_locality.map(COHORT)
    reached = selected.d_grocery_core.le(800)
    convenient = selected.d_standalone_convenience.le(800)

    def comparisons(group_name):
        return {group: dict(addresses=len(rows), population=float(rows.wB.sum()),
                            core=float(rows.wB[reached[rows.index]].sum() / rows.wB.sum()),
                            convenience=float(rows.wB[convenient[rows.index]].sum() / rows.wB.sum()))
                for group, rows in selected.groupby(group_name)}
    within_sa1_date_sensitivity = {}
    for name, multiplier in [('D', .5), ('E', 1.5)]:
        own_weight = np.where(selected.recent, multiplier, 1)
        sa1_weight = selected.sa1.map(
            subset.addresses + (multiplier - 1) * subset.recent)
        address_weight = selected.sa1.map(subset['mass_' + name]) * own_weight / sa1_weight
        within_sa1_date_sensitivity[name] = {
            era: float(address_weight[rows.index][reached[rows.index]].sum()
                       / address_weight[rows.index].sum())
            for era, rows in selected.groupby('era')
        }

    sa2 = subset.groupby('sa2').agg(erp2025=('erp2025', 'first'), retained_sa1s=('census', 'size'),
                                  **{label: ('mass_' + label, 'sum') for label in 'ABCDE'})
    sa2['all_sa1s'] = sa1.groupby('sa2').size()
    audit_sa2 = sa2.loc[subset[subset.study_locality.notna()].sa2.unique()].copy()
    audit_sa2.to_csv(Path(__file__).with_name('sa2-reconciliation.csv'))
    checks = dict(weights_match=weights_match, study_address_matches=len(selected),
                  study_population={m: float(selected['w' + m].sum()) for m in 'ABCDE'},
                  cohort_by_address_record_date=comparisons('date_cohort'),
                  within_sa1_date_sensitivity=within_sa1_date_sensitivity,
                  cohort_by_point_geography=comparisons('point_cohort'),
                  inconsistent_locality_rows=int((selected.study_locality !=
                                                  selected.sa1.map(subset.study_locality)).sum()),
                  outside_study_sal_rows=int((~valid_sal).sum()),
                  approved_points_eligible_in_study=len(selected),
                  unique_coordinates_in_study=len(selected[['lon', 'lat']].drop_duplicates()),
                  study_missing_creation_date=int(selected.pfi_created.isna().sum()),
                  study_address_classes=selected.address_class.value_counts().to_dict(),
                  study_primary_flags=selected.is_primary.value_counts(dropna=False).rename(
                      index=lambda v: str(v)).to_dict())
    print(json.dumps(checks, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
