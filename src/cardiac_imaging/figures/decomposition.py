"""Figure 1: billed services, FFS enrollment (one national panel) and utilization rate; 5 imaging modalities + resting TTE (+ comparators when on)."""
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

from .. import config
from ..style import COLOR_ENROLLMENT, COLOR_RATE, COLOR_VOLUME, FIG1_ORDER
from .export import save_pub_fig

ROW_CONFIG = [   # (column, y label, colour, marker); the enrollment row is drawn once, spanning every column
    ('total_services', 'Billed services',                    COLOR_VOLUME,     'o'),
    ('enrollment',     'National FFS enrollment',            COLOR_ENROLLMENT, 's'),
    ('rate_per_1000',  'Services per 1000 FFS beneficiaries', COLOR_RATE,       'D'),
]

TITLES = {'Cardiac MRI': 'Cardiac MRI\n(stress CMR included)',
          config.TTE_LABEL: 'Resting Transthoracic\nEcho (TTE; context)',
          config.ICA_LABEL: 'Invasive Coronary\nAngiography (ICA)',
          config.TAVR_LABEL: 'Transcatheter Aortic Valve\nReplacement (TAVR)',
          config.CACS_LABEL: 'Coronary Artery\nCalcium Score (CACS)'}


def _fmt(col_name, v):
    """Point label: 1.88M / 59.4K services, 38.0M enrollees, 5.90 per 1000."""
    if col_name == 'enrollment':
        return f'{v/1e6:.1f}M'
    if col_name == 'total_services':
        return f'{v/1e6:.2f}M' if v >= 1_000_000 else f'{v/1e3:.1f}K'
    return f'{v:.2f}'


def _series(ax, years, vals, col_name, color, marker, years_all, label_all=False):
    """One line with first- and last-year labels (every year when label_all); y axis spans the data, not zero."""
    ax.plot(years, vals, marker=marker, color=color, linewidth=2.2, markersize=7, zorder=3)
    idx = range(len(years)) if label_all else (0, len(years) - 1)
    for i in idx:   # first label sits right of its point, last label left of it, so neither leaves the axes;
        ha = 'center' if label_all else ('left' if i == 0 else 'right')   # and below the point when the line rises
        j = i + 1 if i == 0 else i - 1                                      # away from it, so the label is off the line
        below = (not label_all) and vals[j] > vals[i]
        ax.annotate(_fmt(col_name, vals[i]), (years[i], vals[i]), textcoords='offset points',
                    xytext=(0, -14 if below else 9), fontsize=10, ha=ha, color=color, fontweight='bold')
    ax.set_xticks(years_all)
    ax.tick_params(labelsize=10)
    ax.grid(True, alpha=0.2)
    if col_name == 'enrollment':
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x/1e6:.0f}M'))
    elif col_name == 'total_services':
        if vals.max() >= 1_000_000:
            ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x/1e6:.1f}M'))
        else:
            ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x/1e3:.0f}K'))
    ymin, ymax = vals.min(), vals.max()
    yrange = ymax - ymin if ymax != ymin else ymax * 0.1
    ax.set_ylim(ymin - yrange * 0.15, ymax + yrange * 0.3)   # truncated axis (stated in the legend); no shading


def plot_figure1(decomp_df):
    """Draw and save Figure 1: services (top row) and rate (bottom row) per column of FIG1_ORDER, enrollment once (middle)."""
    procs = [p for p in FIG1_ORDER if p in set(decomp_df['procedure_category'])]
    fig = plt.figure(figsize=(4.4 * len(procs), 12))
    outer_gs = gridspec.GridSpec(3, len(procs), hspace=0.4, wspace=0.35, height_ratios=[1, 0.55, 1],
                                 left=0.05, right=0.98, top=0.95, bottom=0.06)
    years_all = sorted(decomp_df['year'].unique())

    for col_idx, proc in enumerate(procs):
        sub = decomp_df[decomp_df['procedure_category'] == proc].sort_values('year')
        years = sub['year'].values
        for row_idx, (col_name, row_label, color, marker) in [(0, ROW_CONFIG[0]), (2, ROW_CONFIG[2])]:
            ax = fig.add_subplot(outer_gs[row_idx, col_idx])
            _series(ax, years, sub[col_name].values, col_name, color, marker, years_all)
            if row_idx == 0:
                ax.set_title(TITLES.get(proc, proc), fontsize=13, fontweight='bold', pad=10)
                ax.set_xticklabels([])
            else:
                ax.set_xlabel('Year', fontsize=11)
            if col_idx == 0:
                ax.set_ylabel(row_label, fontsize=11, fontweight='bold')

    # enrollment is the same national series for every modality: one wide panel instead of one copy per column
    enr = (decomp_df[['year', 'enrollment']].drop_duplicates('year').sort_values('year'))
    col_name, row_label, color, marker = ROW_CONFIG[1]
    ax = fig.add_subplot(outer_gs[1, :])
    _series(ax, enr['year'].values, enr['enrollment'].values, col_name, color, marker, years_all, label_all=True)
    ax.set_ylabel(row_label, fontsize=11, fontweight='bold')
    ax.set_xticklabels([])
    save_pub_fig(fig, 'figure1_decomposition', config.TIFF_PANEL_DPI)
