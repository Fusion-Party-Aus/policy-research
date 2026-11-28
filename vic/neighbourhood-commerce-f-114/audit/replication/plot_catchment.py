"""Draw the distinction between access to the proposed shop and any shop."""
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[2]
FIGURES = ROOT / 'audit/figures'

for name in ('Outfit-400.ttf', 'Outfit-700.ttf'):
    font_manager.fontManager.addfont(str(ROOT / 'assets/fonts/static' / name))
plt.rcParams.update({'font.family': 'Outfit', 'svg.fonttype': 'path', 'text.color': '#201532'})

candidate = json.loads((ROOT / 'outputs/hypothetical_summary.json').read_text())
observations = [
    ('Hypothetical shop', candidate['residents_access_proposed_shop_800m'], '#56349a'),
    ('Existing shops only', candidate['residents_access_any_after_800m']
     - candidate['residents_access_proposed_shop_800m'], '#17665f'),
]
with (FIGURES / 'shop-reach.csv').open('w', newline='') as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(['group', 'modelled_residents'])
    writer.writerows((name, value) for name, value, _ in observations)

for width, fontsize, variant in [(7, 14, 'desktop'), (3.7, 12, 'mobile')]:
    fig = plt.figure(figsize=(width, 2.6), facecolor='#ffffff')
    ax = fig.add_axes((.06, .12, .88, .53))
    ax.set_axis_off()
    heading = 'Walking reach after adding a shop'
    if variant == 'mobile':
        heading = 'Walking reach after\nadding a shop'
    fig.text(.06, .94, heading, va='top', fontsize=fontsize + 4, fontweight='bold')
    fig.text(.06, .675, 'Modelled Strathtulloh residents within 800 m', fontsize=fontsize - 1)
    ax.set_xlim(0, 3600)
    ax.set_ylim(-.8, 1.9)
    for i, (name, value, colour) in enumerate(observations):
        y = 1 - i
        ax.text(0, y + .34, f'{name}   {value:,.0f}', fontsize=fontsize, va='bottom')
        ax.barh(y, value, height=.48, color=colour)
    fig.text(.06, .055, 'F-114  |  One hypothetical location, with no parcel selected', fontsize=fontsize - 3)
    fig.savefig(FIGURES / f'shop-reach-{variant}.png', dpi=160)
    if variant == 'desktop':
        fig.savefig(FIGURES / 'shop-reach.svg')
        fig.savefig(FIGURES / 'shop-reach.pdf')
    plt.close(fig)
