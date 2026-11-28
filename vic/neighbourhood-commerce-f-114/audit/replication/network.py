"""Independent sparse routing with the archived walk topology and POI inventory."""
import argparse
import json
from collections import Counter
from pathlib import Path

import geopandas as gpd
import numpy as np
import osmnx as ox
import pandas as pd
from pyproj import Transformer
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'data/raw'
OUT = ROOT / 'outputs'
ROAD_TYPES = {'trunk', 'primary', 'secondary', 'tertiary', 'residential',
              'unclassified', 'living_street'}


def coverage(distances, frame, limit=800):
    return {era: float(group.wB[distances[group.index] <= limit].sum() / group.wB.sum())
            for era, group in frame.groupby('era')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--outputs', type=Path, default=OUT)
    parser.add_argument('--suffix', default='')
    args = parser.parse_args()
    outputs = args.outputs
    graph = ox.load_graphml(RAW / 'walk_graph_all.graphml')
    nodes = list(graph.nodes)
    index = {node: i for i, node in enumerate(nodes)}
    coordinates = np.array([(graph.nodes[n]['x'], graph.nodes[n]['y']) for n in nodes])
    project = Transformer.from_crs(4326, 32755, always_xy=True).transform
    xy = np.column_stack(project(*coordinates.T))
    tree = cKDTree(xy)
    edges = {}
    unrestricted = {}
    road_neighbours = {}
    legacy_road_nodes = set()
    restrictions = Counter()
    for src, dst, tags in graph.edges(data=True):
        key = (index[src], index[dst])
        length = tags['length']
        if not np.isfinite(length) or length < 0:
            raise ValueError('Invalid edge length')
        edges[key] = min(length, edges.get(key, np.inf))
        access = tags.get('access', [])
        if isinstance(access, str):
            access = [access]
        if not {'private', 'no'}.intersection(access):
            unrestricted[key] = min(length, unrestricted.get(key, np.inf))
        highway = tags.get('highway', [])
        if isinstance(highway, str):
            highway = [highway]
        if highway and highway[0] in ROAD_TYPES:
            legacy_road_nodes.add(src)
        if ROAD_TYPES.intersection(highway):
            road_neighbours.setdefault(src, set()).add(dst)
            road_neighbours.setdefault(dst, set()).add(src)
        for field in ('access', 'foot', 'crossing', 'surface', 'sidewalk'):
            restrictions[field + '_tagged'] += field in tags
            restrictions[field + '_no_or_private'] += str(tags.get(field)) in ('no', 'private')
    row, col = zip(*edges)
    adj = csr_matrix((list(edges.values()), (row, col)), shape=(len(nodes), len(nodes)))
    reverse = adj.T.tocsr()
    row, col = zip(*unrestricted)
    conservative = csr_matrix((list(unrestricted.values()), (col, row)), shape=adj.shape)

    addresses = pd.read_csv(outputs / 'address_access.csv')
    snap, address_nodes = tree.query(np.column_stack(project(addresses.lon, addresses.lat)))
    archived_nodes = addresses.node.map(index).to_numpy()
    if not np.array_equal(address_nodes, archived_nodes) or not np.allclose(snap, addresses.snap_m):
        raise ValueError('Independent address snapping differs from archived snapping')

    inventory = pd.read_csv(outputs / 'amenity_inventory_corrected.csv')
    inventory = inventory[inventory.lat.notna() & (inventory.primary_eligible |
                          inventory.access_alternative)].reset_index(drop=True)
    destinations = inventory[inventory.use_class.isin(['supermarket', 'standalone_convenience'])].copy()
    dest_snap, dest_nodes = tree.query(np.column_stack(project(destinations.lon, destinations.lat)))
    zones = gpd.read_file(RAW / 'melton_zones.json').to_crs(4326)
    commercial = zones[zones.zone_code.isin(
        {'C1Z', 'C2Z', 'C3Z', 'MUZ', 'ACZ', 'B1Z', 'B2Z', 'B3Z', 'B4Z', 'B5Z'}
    )].geometry.union_all()
    standalone = destinations.use_class.eq('standalone_convenience').to_numpy()
    outside_commercial = ~gpd.GeoSeries(gpd.points_from_xy(destinations.lon, destinations.lat),
                                        crs=4326).within(commercial).to_numpy()
    distances = np.empty((len(destinations), len(addresses)))
    old_direction = np.empty_like(distances)
    restricted = np.empty_like(distances)
    for i, (node, tail) in enumerate(zip(dest_nodes, dest_snap)):
        distances[i] = dijkstra(reverse, indices=node, limit=1600)[address_nodes] + snap + tail
        restricted[i] = dijkstra(conservative, indices=node, limit=1600)[address_nodes] + snap + tail
        old_direction[i] = dijkstra(adj, indices=node, limit=1600)[address_nodes] + snap + tail
    base = distances.min(axis=0)
    checks = {}
    for name, mask in {'grocery_core': np.ones(len(dest_nodes), dtype=bool),
                       'standalone_convenience': standalone,
                       'distributed_grocery': standalone & outside_commercial,
                       'supermarket': ~standalone}.items():
        calculation = distances[mask].min(axis=0)
        archived = addresses['d_' + name].to_numpy()
        checks[name] = dict(shares=coverage(calculation, addresses),
                            differences_by_threshold={
            t: int(np.count_nonzero((calculation <= t) != (archived <= t)))
            for t in (200, 400, 800, 1000, 1600)
        })
    checks['archive_direction_threshold_disagreement'] = int(np.count_nonzero(
        (base <= 800) != (old_direction.min(axis=0) <= 800)))
    checks['core_with_origin_snaps_at_most_150m'] = coverage(np.where(snap <= 150, base, np.inf), addresses)
    checks['core_without_external_retailers'] = coverage(
        distances[destinations.in_study.to_numpy()].min(axis=0), addresses)
    checks['core_primary_only'] = coverage(distances[destinations.primary_eligible.to_numpy()].min(axis=0), addresses)
    checks['core_excluding_access_no_or_private'] = coverage(restricted.min(axis=0), addresses)
    checks['core_destination_snap_at_most_75m'] = coverage(distances[dest_snap <= 75].min(axis=0), addresses)
    checks['core_without_sample_ambiguities'] = coverage(distances[
        ~destinations.record_id.isin(['01fb5ddc4779', '4297ea5d8e52', '22bf116747bf', 'f0683535e3e4'])
    ].min(axis=0), addresses)
    checks['convenience_if_friendly_grocer_reclassified'] = coverage(distances[
        standalone | destinations.record_id.eq('d9b8471446c2').to_numpy()
    ].min(axis=0), addresses)
    checks['nonreciprocal_arcs'] = sum((b, a) not in edges for a, b in edges)
    checks['network_tags'] = dict(restrictions)
    leave_one_out = []
    for i, row in enumerate(destinations.itertuples()):
        keep = np.arange(len(destinations)) != i
        leave_one_out.append({
            'record_id': row.record_id, 'name': row.name, 'use_class': row.use_class,
            **{'core_' + era: value for era, value in coverage(distances[keep].min(axis=0), addresses).items()},
            **{'convenience_' + era: value for era, value in coverage(
                distances[keep & standalone].min(axis=0), addresses).items()},
        })
    pd.DataFrame(leave_one_out).to_csv(Path(__file__).with_name(f'retailer-removal{args.suffix}.csv'), index=False)

    strat_mask = addresses.suburb.eq('STRATHTULLOH').to_numpy()
    strat = addresses[strat_mask]
    weights = strat.wB.to_numpy()
    before = base[strat_mask]
    total = weights.sum()
    selected = int(json.loads((outputs / 'hypothetical_summary.json').read_text())['best_candidate']['node'])

    def score(node, entrance, routing=reverse, baseline=before):
        all_distances = dijkstra(routing, indices=index[node], limit=800)[address_nodes] + snap + entrance
        distance = all_distances[strat_mask]
        measures = {}
        for threshold in (400, 800):
            reached = distance <= threshold
            old = baseline <= threshold
            measures[str(threshold)] = {
                'share_after': float(weights[reached | old].sum() / total),
                'additional': float(weights[reached & ~old].sum()),
                'store_population': float(weights[reached].sum()),
                'existing_only_population': float(weights[old & ~reached].sum()),
                'store_population_full_study': float(addresses.wB[all_distances <= threshold].sum()),
            }
        return measures

    sal = gpd.read_file(RAW / 'sal/SAL_2021_AUST_GDA2020.shp',
                        bbox=(144.47, -37.78, 144.83, -37.50)).to_crs(4326)
    polygon = sal.loc[sal.SAL_NAME21 == 'Strathtulloh', 'geometry'].union_all()
    inside = gpd.GeoSeries(gpd.points_from_xy(*coordinates.T), crs=4326).within(polygon)
    # The former 500 m screen used the original POI coordinates.
    shop_distance, _ = cKDTree(np.column_stack(project(destinations.lon, destinations.lat))).query(xy)
    candidates = [node for node in nodes if inside.iloc[index[node]] and
                  shop_distance[index[node]] >= 500 and len(road_neighbours.get(node, ())) >= 3]
    solutions = []
    for node in candidates:
        metrics = score(node, 30)['800']
        solutions.append(dict(node=node, longitude=coordinates[index[node], 0],
                              latitude=coordinates[index[node], 1], **metrics))
    pd.DataFrame(solutions).sort_values(['additional', 'node'], ascending=[False, True]).to_csv(
        Path(__file__).with_name(f'intersections{args.suffix}.csv'), index=False)
    _, cut_y = project(144.6, float(strat.lat.median()))
    legacy_eligible = [node for node in legacy_road_nodes if graph.degree(node) >= 3
                       and inside.iloc[index[node]] and xy[index[node], 1] < cut_y
                       and shop_distance[index[node]] >= 500]
    legacy_scores = [(node, score(node, 30)) for node in sorted(legacy_eligible)]
    archive_shortlist = pd.read_csv(outputs / 'hypothetical_strathtulloh.csv').node
    shortest = {str(t): max(legacy_scores, key=lambda item: item[1][str(t)]['additional'])
                for t in (400, 800)}
    checks['candidate'] = dict(node=selected, mapped_road_neighbours=len(road_neighbours.get(selected, ())),
                               results={entrance: score(selected, entrance) for entrance in (0, 30, 100)},
                               excluding_access_no_or_private=score(
                                   selected, 30, conservative, restricted.min(axis=0)[strat_mask]),
                               original_eligibility_nodes_tested=len(legacy_eligible),
                               maximum_original_eligibility={
                                   key: dict(node=node, in_original_shortlist=bool(archive_shortlist.eq(node).any()),
                                             **scores[key])
                                   for key, (node, scores) in shortest.items()},
                               all_suburb_intersections_tested=len(candidates),
                               best_800m_under_alternative_rule=max(solutions, key=lambda row: row['additional']))
    print(json.dumps(checks, indent=2))


if __name__ == '__main__':
    main()
