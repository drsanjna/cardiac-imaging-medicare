"""Figure S4: density IRRs before/after adjustment by specialty."""
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.lines import Line2D

from .. import config
from ..style import GRAY
from .export import save_pub_fig

Y_OFFSET = {'un': +0.17, 'adj': -0.17}
RESULT_X = 1.40     # fixed results gutter: whiskers live in 0.95–1.35, numbers align here
SEP_X    = 1.375

def plot_forest(rows):
    """rows: [(label, share_note, result_dict(irr_un, irr_adj, n_physicians), color), ...]."""
    fig, ax = plt.subplots(figsize=(11.5, 5.8))
    fig.patch.set_facecolor('white')

    for i, (label, share_note, r, color) in enumerate(rows):
        for key, (irr, lo, hi, p) in [('un', r['irr_un']), ('adj', r['irr_adj'])]:
            yy = i + Y_OFFSET[key]
            c = GRAY if key == 'un' else color
            marker = 'o' if key == 'un' else 's'
            ax.plot([lo, hi], [yy, yy], color=c, lw=2.4, zorder=2, solid_capstyle='round')
            ax.scatter([irr], [yy], color=c, s=95, marker=marker, zorder=3,
                       edgecolors='white', linewidths=1)
            pstr = 'P<0.001' if p < 0.001 else f'P={p:.3f}'
            ax.text(RESULT_X, yy, f"{irr:.3f}    {pstr}", va='center', ha='left',
                    fontsize=10, fontfamily='monospace', color='#333333')

    ax.text(RESULT_X, -0.62, 'IRR      P value', va='center', ha='left',
            fontsize=9.5, fontfamily='monospace', fontweight='bold', color='#555555')

    ax.axvline(1.0,   color='#777777', lw=1.2, ls='--', zorder=1)
    ax.axvline(SEP_X, color='#dddddd', lw=1.0, zorder=1)

    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(
        [f"{label}\n({note}, n={r['n_physicians']:,})" for label, note, r, _ in rows],
        fontsize=11
    )
    ax.invert_yaxis()
    ax.set_ylim(len(rows) - 0.5, -0.75)

    ax.set_xscale('log')
    xticks = [0.95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35]
    ax.set_xticks(xticks)
    ax.set_xticklabels([f'{t:g}' for t in xticks], fontsize=10)
    ax.xaxis.set_minor_locator(mticker.NullLocator())
    ax.set_xlim(0.95, 1.62)          # room for the results gutter; ticks stop at 1.35
    ax.set_xlabel('Density Incidence Rate Ratio (per +1 NPI per 100,000 FFS beneficiaries)',
                  fontsize=12, fontweight='bold')

    legend_elems = [
        Line2D([0], [0], marker='o', color=GRAY, lw=2.4, markersize=9,
               markeredgecolor='white', label='Unadjusted'),
        Line2D([0], [0], marker='s', color='#444444', lw=2.4, markersize=9,
               markeredgecolor='white', label='Adjusted (age, sex)'),
        Line2D([0], [0], color='#777777', lw=1.2, ls='--', label='Null (IRR = 1.0)'),
    ]
    ax.legend(handles=legend_elems, loc='upper left', fontsize=9.5,
              framealpha=0.95, borderaxespad=0.8, handlelength=1.6)

    ax.grid(True, axis='x', alpha=0.2, linewidth=0.5)
    ax.spines[['top', 'right']].set_visible(False)

    # no in-image title or caption: the manuscript legend carries them (user 2026-12-28)
    plt.tight_layout()
    save_pub_fig(fig, 'figureS4_density_irr_forest', config.TIFF_LINEART_DPI)
