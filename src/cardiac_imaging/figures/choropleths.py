"""State choropleths: Figure 2 (all five modalities, one row each: base year / end year / change), the comparator maps
(same 3-panel layout, one per procedure, only when the comparators are on) and Figure S6 (end-year panel, shared log scale)."""
import math
import textwrap

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .. import config
from ..style import (CHORO_FONT, DELTA_SCALE, GREEN_SCALE, PROC_ORDER, PURPLE_SCALE, display_label, COMPARATOR_MAP_FIG_START,
                     MAP_FIG_NUM)
from .export import save_plotly

_GEOS = dict(scope='usa', projection_type='albers usa',
             showlakes=True, lakecolor='rgb(200,220,240)', bgcolor='white')


NO_DATA_GREY = '#9e9e9e'

# Comparator maps, numbered right after the modality maps (style.COMPARATOR_MAP_FIG_START): (label, figure number, footnote).
_COMPARATOR_NOTES = [
    (config.ICA_LABEL, 'ICA = diagnostic catheterization with coronary angiography, CPT 93454–93461.'),
    (config.TAVR_LABEL, 'TAVR = transcatheter aortic valve replacement, CPT 33361–33366. Usually billed by two '
                        'co-surgeons, so services ≈ 2 × procedures.'),
    (config.CACS_LABEL, 'CACS = coronary artery calcium score, CPT 75571.'),
]
COMPARATOR_MAPS = [(label, COMPARATOR_MAP_FIG_START + i, note)
                   for i, (label, note) in enumerate(n for n in _COMPARATOR_NOTES if n[0] in config.COMPARATORS)]   # empty when off
ALL_STATES = sorted(config.STATE_ABBR_MAP.values())   # 50 states + DC
PANEL_STEM = f'figureS6_panel_all_modalities_{config.END_YEAR}'   # Figure S6
MERGED_STEM = f'figure{MAP_FIG_NUM}_state_rate_maps'   # Figure 2: the five modalities, one row each
ROW_LETTERS = 'ABCDE'
LOG_TICKS = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100]   # candidate ticks for the shared log colour scale


def map_stem(proc, fig_num):
    """File stem of a comparator state-map figure, e.g. figure3_tavr_state_maps."""
    return f'figure{fig_num}_{proc.lower().replace(" ", "_")}_state_maps'


def plot_comparator_state_maps(label, fig_num, note, state_rates_2018, state_rates_2023, delta_df):
    """A comparator's state map (Figures 3–5 when the comparators are on), one row of Figure 2's layout; a state with no rows in a year is grey."""
    for year, rates_ in [(config.BASE_YEAR, state_rates_2018), (config.END_YEAR, state_rates_2023)]:
        missing = sorted(set(ALL_STATES) - set(rates_.loc[rates_['procedure_category'] == label, 'state']))
        if missing:
            note += f" No {year} rows for {', '.join(missing)} (none or suppressed): grey, no change shown."
    plot_one_state_map(label, fig_num, state_rates_2018, state_rates_2023, delta_df, note=note,
                       grey_all_missing=True)


def plot_one_state_map(proc, fig_num, state_rates_2018, state_rates_2023, delta_df, note='', grey_all_missing=False):
    """Draw and save one 3-panel (base year / end year / change) state map for a comparator procedure `proc`.

    The five modalities are drawn together by plot_merged_state_maps (Figure 2); this single-row figure is used for the
    comparators. States with end-year rows but none in the base year are grey on the base-year and change panels. With
    grey_all_missing, every state of the 50 + DC without data in a panel is grey there (used for comparators with sparse coverage).
    """
    p2018 = state_rates_2018[state_rates_2018['procedure_category'] == proc]
    p2023 = state_rates_2023[state_rates_2023['procedure_category'] == proc]
    p_delta = delta_df[delta_df['procedure_category'] == proc].dropna(subset=['rate_delta'])
    if p2023.empty:
        print(f"  No data for {proc} — skipping")
        return

    all_rates = pd.concat([p2018['rate_per_1000'], p2023['rate_per_1000']])
    rate_min, rate_max = all_rates.min(), all_rates.max()

    fig = make_subplots(
        rows=1, cols=3,
        specs=[[{'type': 'choropleth'}] * 3],
        subplot_titles=[str(config.BASE_YEAR), str(config.END_YEAR), f'Change ({config.END_YEAR} − {config.BASE_YEAR})'],
        horizontal_spacing=0.02,
    )
    fig.add_trace(go.Choropleth(
        locations=p2018['state'], z=p2018['rate_per_1000'],
        locationmode='USA-states', colorscale=PURPLE_SCALE,
        zmin=rate_min, zmax=rate_max,
        colorbar=dict(title='Rate/1K', len=0.6, x=0.29, thickness=14, tickfont=CHORO_FONT),
        marker_line_color='white', marker_line_width=0.5,
        hovertemplate='<b>%{location}</b><br>Rate: %{z:.2f}/1K<extra></extra>',
    ), row=1, col=1)
    fig.add_trace(go.Choropleth(
        locations=p2023['state'], z=p2023['rate_per_1000'],
        locationmode='USA-states', colorscale=PURPLE_SCALE,
        zmin=rate_min, zmax=rate_max,
        colorbar=dict(title='Rate/1K', len=0.6, x=0.62, thickness=14, tickfont=CHORO_FONT),
        marker_line_color='white', marker_line_width=0.5,
        hovertemplate='<b>%{location}</b><br>Rate: %{z:.2f}/1K<extra></extra>',
    ), row=1, col=2)
    delta_abs_max = max(abs(p_delta['rate_delta'].min()), abs(p_delta['rate_delta'].max()), 0.01)
    fig.add_trace(go.Choropleth(
        locations=p_delta['state'], z=p_delta['rate_delta'],
        locationmode='USA-states', colorscale=DELTA_SCALE,
        zmid=0, zmin=-delta_abs_max, zmax=delta_abs_max,
        colorbar=dict(title='Δ Rate/1K', len=0.6, x=0.96, thickness=14, tickfont=CHORO_FONT),
        marker_line_color='white', marker_line_width=0.5,
        hovertemplate='<b>%{location}</b><br>Δ Rate: %{z:+.2f}/1K<extra></extra>',
    ), row=1, col=3)

    if grey_all_missing:
        grey = {col: sorted(set(ALL_STATES) - set(p['state'])) for col, p in [(1, p2018), (2, p2023), (3, p_delta)]}
    else:
        no_base = sorted(set(p2023['state']) - set(p2018['state']))
        grey = {1: no_base, 3: no_base}
    for col, states in grey.items():   # no data: solid grey (not white, which means "no change" on the delta scale)
        if states:
            fig.add_trace(go.Choropleth(
                locations=states, z=[0] * len(states), locationmode='USA-states',
                colorscale=[[0, NO_DATA_GREY], [1, NO_DATA_GREY]], showscale=False,
                marker_line_color='white', marker_line_width=0.5,
                hovertemplate='<b>%{location}</b><br>No data<extra></extra>',
            ), row=1, col=col)

    note_lines = textwrap.wrap(note, 170)
    height = 430 + (20 * len(note_lines) if note else 0)   # grow the figure for the footnote, keep map size
    fig.update_geos(**_GEOS)
    fig.update_annotations(font=dict(size=18))
    fig.update_layout(
        title=dict(
            text=(f'<b>Figure {fig_num}.</b> {display_label(proc)} — Rate per 1,000 FFS Beneficiaries by State<br>'
                  f'<span style="font-size:13px">Purple scale: darker = higher rate. '
                  f'Diverging scale (right panel): red = rate decrease, blue = rate increase, '
                  f'white = no change. Territories excluded.</span>'),
            font=dict(size=18), x=0.5, xanchor='center',
        ),
        height=height, width=1500, paper_bgcolor='white',
        margin=dict(l=10, r=10, t=95, b=20 + 20 * len(note_lines) if note else 20),
    )
    if note:   # footnote under the maps (wrapped), so the header matches Figure 2
        fig.add_annotation(text='<br>'.join(note_lines), x=0.5, y=-0.04, xref='paper', yref='paper',
                           yanchor='top', showarrow=False, font=dict(size=13))
    # width 1500 × scale 3 = 4500 px ≈ 300 DPI at a 15-inch print width
    save_plotly(fig, f'{map_stem(proc, fig_num)}.png', width=1500, height=height)


def shared_log_scale(rates):
    """zmin/zmax (log10) and tick values/labels in natural units for one colour scale shared by every modality.

    Rates span two orders of magnitude (SPECT ~50/1,000, CMR ~1/1,000), so a shared linear scale would leave the low-rate
    maps uniformly pale; log10 keeps every map readable while one scale lets the reader compare modalities.
    """
    rates = pd.Series(rates, dtype=float)
    rates = rates[rates > 0]
    zmin, zmax = math.log10(rates.min()), math.log10(rates.max())
    ticks = [t for t in LOG_TICKS if zmin <= math.log10(t) <= zmax]
    return zmin, zmax, [math.log10(t) for t in ticks], [f'{t:g}' for t in ticks]


def plot_all_modalities_panel(state_rates_2023):
    """Figure S6: end-year state rates for all five modalities, one panel each, on one shared log10 colour scale."""
    data = state_rates_2023[state_rates_2023['procedure_category'].isin(PROC_ORDER) & (state_rates_2023['rate_per_1000'] > 0)]
    if data.empty:
        print("  No data for the all-modality panel — skipping")
        return
    zmin, zmax, tickvals, ticktext = shared_log_scale(data['rate_per_1000'])
    fig_panel = make_subplots(
        rows=2, cols=3,
        specs=[[{'type': 'choropleth'}] * 3, [{'type': 'choropleth'}] * 2 + [None]],
        subplot_titles=[display_label(p) for p in PROC_ORDER],
        horizontal_spacing=0.02, vertical_spacing=0.08,
    )
    positions = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2)]
    for i, (proc, (row, col)) in enumerate(zip(PROC_ORDER, positions)):
        pdata = data[data['procedure_category'] == proc]
        if pdata.empty:
            continue
        fig_panel.add_trace(go.Choropleth(
            locations=pdata['state'], z=np.log10(pdata['rate_per_1000']), customdata=pdata['rate_per_1000'],
            locationmode='USA-states', colorscale=GREEN_SCALE, zmin=zmin, zmax=zmax,
            colorbar=dict(title='Rate/1K<br>(log scale)', len=0.45, thickness=14, x=0.98, y=0.27,
                          tickvals=tickvals, ticktext=ticktext, tickfont=CHORO_FONT),
            marker_line_color='white', marker_line_width=0.5,
            showscale=(i == 0),
            hovertemplate='<b>%{location}</b><br>Rate: %{customdata:.2f}/1K<extra></extra>',
        ), row=row, col=col)
    fig_panel.update_geos(**_GEOS)
    fig_panel.update_annotations(font=dict(size=18))
    fig_panel.update_layout(
        title=dict(text=f'<b>Supplemental Figure S6. Cardiac Imaging Rates by State ({config.END_YEAR}) — All Modalities</b>'
                        '<br><span style="font-size:13px">One green scale shared by all five maps (log10 of the rate per '
                        '1,000 FFS beneficiaries; darker = higher rate), so shades are comparable between modalities.<br>'
                        'Green, not purple, because this scale differs from the per-modality scales of Figure 2.</span>',
                   font=dict(size=20), x=0.5, xanchor='center', y=0.95, yanchor='top'),
        height=740, width=1400, paper_bgcolor='white',
        margin=dict(l=10, r=10, t=130, b=20),
    )
    save_plotly(fig_panel, f'{PANEL_STEM}.png', width=1400, height=740)


def _geo_domains(fig, rows, cols):
    """{(row, col): (x-domain, y-domain)} of every geo subplot, read back from the layout so labels align exactly."""
    out, k = {}, 0
    for r in range(1, rows + 1):
        for c in range(1, cols + 1):
            k += 1
            geo = fig.layout['geo' if k == 1 else f'geo{k}']
            out[(r, c)] = (tuple(geo.domain.x), tuple(geo.domain.y))
    return out


def plot_merged_state_maps(state_rates_2018, state_rates_2023, delta_df, fig_num=MAP_FIG_NUM):
    """Figure 2: every modality's base-year / end-year / change maps as rows (5 × 3) in one figure.

    Each row keeps its own scales (the two rate maps share one purple scale; the change map has its own diverging scale
    centred at zero), because the modalities differ by two orders of magnitude. Row labels (A–E, modality), column headers
    and colour bars are positioned from the subplot domains read back from the layout, so they line up with the maps.
    """
    procs = [p for p in PROC_ORDER if not state_rates_2023[state_rates_2023['procedure_category'] == p].empty]
    if not procs:
        print("  No data for the merged state maps — skipping")
        return
    rows, cols = len(procs), 3
    fig = make_subplots(rows=rows, cols=cols, specs=[[{'type': 'choropleth'}] * cols] * rows,
                        horizontal_spacing=0.02, vertical_spacing=0.025)
    domains = _geo_domains(fig, rows, cols)
    for r, proc in enumerate(procs, start=1):
        p2018 = state_rates_2018[state_rates_2018['procedure_category'] == proc]
        p2023 = state_rates_2023[state_rates_2023['procedure_category'] == proc]
        p_delta = delta_df[delta_df['procedure_category'] == proc].dropna(subset=['rate_delta'])
        all_rates = pd.concat([p2018['rate_per_1000'], p2023['rate_per_1000']])
        rate_min, rate_max = all_rates.min(), all_rates.max()
        delta_abs_max = max(abs(p_delta['rate_delta'].min()), abs(p_delta['rate_delta'].max()), 0.01)
        y0, y1 = domains[(r, 1)][1]
        y_mid, bar_len = (y0 + y1) / 2, 0.8 * (y1 - y0)
        for c, pdata in [(1, p2018), (2, p2023)]:
            fig.add_trace(go.Choropleth(
                locations=pdata['state'], z=pdata['rate_per_1000'], locationmode='USA-states',
                colorscale=PURPLE_SCALE, zmin=rate_min, zmax=rate_max, showscale=(c == 2),
                colorbar=dict(title='Rate/1K', len=bar_len, y=y_mid, x=domains[(r, 2)][0][1] - 0.02, thickness=12,
                              tickfont=CHORO_FONT),
                marker_line_color='white', marker_line_width=0.5,
                hovertemplate='<b>%{location}</b><br>Rate: %{z:.2f}/1K<extra></extra>',
            ), row=r, col=c)
        fig.add_trace(go.Choropleth(
            locations=p_delta['state'], z=p_delta['rate_delta'], locationmode='USA-states',
            colorscale=DELTA_SCALE, zmid=0, zmin=-delta_abs_max, zmax=delta_abs_max,
            colorbar=dict(title='Δ Rate/1K', len=bar_len, y=y_mid, x=domains[(r, 3)][0][1] - 0.02, thickness=12,
                          tickfont=CHORO_FONT),
            marker_line_color='white', marker_line_width=0.5,
            hovertemplate='<b>%{location}</b><br>Δ Rate: %{z:+.2f}/1K<extra></extra>',
        ), row=r, col=3)
        no_base = sorted(set(p2023['state']) - set(p2018['state']))
        for c in (1, 3):   # no base-year data: solid grey (white would read as "no change")
            if no_base:
                fig.add_trace(go.Choropleth(
                    locations=no_base, z=[0] * len(no_base), locationmode='USA-states',
                    colorscale=[[0, NO_DATA_GREY], [1, NO_DATA_GREY]], showscale=False,
                    marker_line_color='white', marker_line_width=0.5,
                    hovertemplate='<b>%{location}</b><br>No data<extra></extra>',
                ), row=r, col=c)
        # row label in the left margin, centred on this row's maps
        fig.add_annotation(text=f'<b>{ROW_LETTERS[r - 1]}</b><br>{display_label(proc).replace(" (", "<br>(")}',
                           x=-0.005, y=y_mid, xref='paper', yref='paper', xanchor='right', yanchor='middle',
                           showarrow=False, align='right', font=dict(size=16), name='row_label')
    # column headers once, centred over each column of the top row
    for c, text in enumerate([str(config.BASE_YEAR), str(config.END_YEAR),
                              f'Change ({config.END_YEAR} − {config.BASE_YEAR})'], start=1):
        (x0, x1), (_, y1) = domains[(1, c)]
        fig.add_annotation(text=f'<b>{text}</b>', x=(x0 + x1) / 2, y=y1 + 0.004, xref='paper', yref='paper',
                           xanchor='center', yanchor='bottom', showarrow=False, font=dict(size=18), name='col_header')
    row_px = 290
    height = 120 + row_px * rows
    fig.update_geos(**_GEOS)
    fig.update_layout(
        title=dict(
            text=(f'<b>Figure {fig_num}.</b> State utilization rates by modality, {config.BASE_YEAR} and {config.END_YEAR}, and their change<br>'
                  f'<span style="font-size:13px">Rows: one modality each; its {config.BASE_YEAR} and {config.END_YEAR} maps '
                  'share one purple scale (darker = higher rate); scales differ between rows.<br>'
                  'Change panel: red = decrease, blue = increase, white = no change; grey = no base-year rows. '
                  'Territories excluded.</span>'),
            font=dict(size=18), x=0.5, xanchor='center', y=0.985, yanchor='top'),
        height=height, width=1500, paper_bgcolor='white',
        margin=dict(l=200, r=10, t=120, b=15),
    )
    save_plotly(fig, f'{MERGED_STEM}.png', width=1500, height=height)
