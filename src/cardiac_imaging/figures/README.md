# `src/cardiac_imaging/figures/`

> Figures: every publication figure (1–9, S1–S2, state panel) plus PNG/TIFF export helpers.

[← Project README](../../../README.md)

## How it connects

Solid `A --> B` = B imports A (A feeds B). Dotted = A runs B. Other directories are collapsed to one box.

```mermaid
flowchart LR
  subgraph here["src/cardiac_imaging/figures/"]
    n_catalog_py["catalog.py"]
    n_change_py["change.py"]
    n_choropleths_py["choropleths.py"]
    n_decomposition_py["decomposition.py"]
    n_density_py["density.py"]
    n_export_py["export.py"]
    n_forest_py["forest.py"]
    n_market_share_py["market_share.py"]
    n_ranked_change_py["ranked_change.py"]
    n_rate_trends_py["rate_trends.py"]
  end
  n_analysis_["analysis/"]
  n_app_["app/"]
  n_config_py["config.py"]
  n_pipeline_py["pipeline.py"]
  n_reporting_["reporting/"]
  n_style_py["style.py"]
  n_analysis_ --> n_change_py
  n_analysis_ --> n_density_py
  n_analysis_ --> n_market_share_py
  n_catalog_py --> n_app_
  n_catalog_py --> n_reporting_
  n_change_py --> n_pipeline_py
  n_choropleths_py --> n_pipeline_py
  n_config_py --> n_catalog_py
  n_config_py --> n_change_py
  n_config_py --> n_choropleths_py
  n_config_py --> n_decomposition_py
  n_config_py --> n_density_py
  n_config_py --> n_export_py
  n_config_py --> n_forest_py
  n_config_py --> n_market_share_py
  n_config_py --> n_ranked_change_py
  n_config_py --> n_rate_trends_py
  n_decomposition_py --> n_pipeline_py
  n_density_py --> n_pipeline_py
  n_export_py --> n_change_py
  n_export_py --> n_choropleths_py
  n_export_py --> n_decomposition_py
  n_export_py --> n_density_py
  n_export_py --> n_forest_py
  n_export_py --> n_market_share_py
  n_export_py --> n_ranked_change_py
  n_export_py --> n_rate_trends_py
  n_forest_py --> n_pipeline_py
  n_market_share_py --> n_pipeline_py
  n_ranked_change_py --> n_pipeline_py
  n_rate_trends_py --> n_pipeline_py
  n_style_py --> n_catalog_py
  n_style_py --> n_change_py
  n_style_py --> n_choropleths_py
  n_style_py --> n_decomposition_py
  n_style_py --> n_density_py
  n_style_py --> n_forest_py
  n_style_py --> n_market_share_py
  n_style_py --> n_ranked_change_py
  n_style_py --> n_rate_trends_py
```

## Files

| File | What it does |
|---|---|
| [`catalog.py`](catalog.py) | Catalog of every output figure: file stem → label, section, title and caption (feeds the run gallery and PDF). |
| [`change.py`](change.py) | Figure S5: partial-regression plot of the change-on-change count model, base year → end year. |
| [`choropleths.py`](choropleths.py) | State choropleths: one 3-panel map per modality (Figures 2–6) and comparator, the five modalities merged into one |
| [`decomposition.py`](decomposition.py) | Figure 1: volume vs FFS enrollment vs utilization rate, 3 metrics × 5 imaging modalities + resting TTE (+ comparators when on). |
| [`density.py`](density.py) | Figures S1, S2, S3: state CTA rate vs physician density with unadjusted/adjusted NB fits and inline IRRs. |
| [`export.py`](export.py) | Save figures to OUTPUT_DIR as PNG (300 DPI) + LZW TIFF in tiff/, and display them only inside notebooks. |
| [`forest.py`](forest.py) | Figure S4: density IRRs before/after adjustment by specialty. |
| [`market_share.py`](market_share.py) | Market-share figure (number = style.MARKET_SHARE_FIG_NUM, the last main-text figure): relative distribution of the five modalities by rural/urban × office/facility, with CTA/CMR/PET zoom insets. |
| [`ranked_change.py`](ranked_change.py) | Ranked CTA-change figure (number = style.RANKED_FIG_NUM): every state by its change in CTA rate per 1,000, base → end year. |
| [`rate_trends.py`](rate_trends.py) | Rate-trend figures (style.RATE_TRENDS_FIG_NUM: cardiac CTA, TAVR procedures, CACS, structural CT; style.FFR_FIG_NUM: invasive FFR, FFR-CT): national rate per |

## Functions

Every function and class in this directory, including internal helpers.

**`catalog.py`**
- `_src(kind)` *(internal)* — {'sources': [...], 'tables': [...]} for one chart kind.

**`change.py`**
- `_p(p)` *(internal)* — 'p<0.001' or 'p=0.012'.
- `plot_change_partial_regression(pr, fits, end_year, base_year, fname)` — Added-variable plot for Δlog CTA ~ Δlog physicians + Δlog FFS: residual vs residual per state, with the

**`choropleths.py`**
- `map_stem(proc, fig_num)` — File stem of a state-map figure, e.g. figure4_spect_state_maps.
- `plot_state_maps(state_rates_2018, state_rates_2023, delta_df)` — One 3-panel map figure per modality, numbered from style.MAP_FIG_START (2–6) in PROC_ORDER.
- `plot_comparator_state_maps(label, fig_num, note, state_rates_2018, state_rates_2023, delta_df)` — A comparator's state map (Figures 10–12), same layout as Figures 3–7; a state with no rows in a year is grey.
- `plot_one_state_map(proc, fig_num, state_rates_2018, state_rates_2023, delta_df, note, grey_all_missing)` — Draw and save one 3-panel (base year / end year / change) state map for `proc`.
- `shared_log_scale(rates)` — zmin/zmax (log10) and tick values/labels in natural units for one colour scale shared by every modality.
- `plot_all_modalities_panel(state_rates_2023)` — Figure S6: end-year state rates for all five modalities, one panel each, on one shared log10 colour scale.
- `_geo_domains(fig, rows, cols)` *(internal)* — {(row, col): (x-domain, y-domain)} of every geo subplot, read back from the layout so labels align exactly.
- `plot_merged_state_maps(state_rates_2018, state_rates_2023, delta_df, fig_num)` — One figure with every modality's base-year / end-year / change maps as rows (5 × 3), replacing Figures 2–6.

**`decomposition.py`**
- `plot_figure1(decomp_df)` — Draw and save Figure 1 (volume, FFS enrollment and rate per column of FIG1_ORDER present in decomp_df, 3 × n).

**`density.py`**
- `plot_density_fit(fit, title, color, fname, n_physicians, tiff_dpi)` — Single panel: scatter + both NB fits + inline text box with unadjusted and adjusted IRR, CI, p.

**`export.py`**
- `in_notebook()` — True when running inside a Jupyter kernel (figures are then shown inline).
- `out_path(name)` — Path for an output file in OUTPUT_DIR (created if needed).
- `tiff_path(stem)` — Path for a submission TIFF in OUTPUT_DIR/tiff (created if needed).
- `save_pub_fig(fig, stem, tiff_dpi)` — Save a matplotlib figure as working PNG (300 DPI) + submission TIFF (LZW), then show/close it.
- `png_to_tiff(png_path, dpi)` — Convert a plotly PNG export to TIFF (in tiff/) with DPI metadata.
- `save_plotly(fig, filename, width, height, scale)` — Write a plotly figure to PNG (+ TIFF unless disabled) and an interactive HTML copy; shows it in notebooks.

**`forest.py`**
- `plot_forest(rows)` — rows: [(label, share_note, result_dict(irr_un, irr_adj, n_physicians), color), ...].

**`market_share.py`**
- `plot_figure2(market_data)` — Draw and save the market-share figure (stacked share per setting with advanced-modality insets).

**`ranked_change.py`**
- `plot_ranked_state_change(deltas, dispersion, end_year, base_year, proc, fname)` — Horizontal lollipop chart: states on the y-axis sorted by Δ rate, Δ rate per 1,000 on the x-axis.

**`rate_trends.py`**
- `plot_rate_trends(decomp_df, procs, fname, fig_num, title, ylabel, note, legend_loc)` — One line per procedure: rate per 1,000 FFS beneficiaries (y) by year (x), end-of-line labels with the last value.
- `plot_ffr_trends(decomp_df)` — FFR figure (style.FFR_FIG_NUM): invasive FFR (93571) and FFR-CT (0501T/0504T, 75580) national rates per 1,000 FFS by year.

## Notes

<!-- BEGIN MANUAL -->
<!-- END MANUAL -->

<!-- Generated by scripts/update_readmes.py — edit docstrings, not this file. -->
