# Work log

One entry per push to `main`, newest first — written automatically by `scripts/work_log.py` from commit messages, the diff and the test run.

## 2026-12-28 22:56 UTC — 2 commits (`10a5fd7..982753c`)

### What was done

- **Figure 1: enrollment row back to one panel per column** (`5a180ec`)
  - The single wide FFS-enrollment panel is replaced by the earlier layout: the same national series drawn in every column's middle row, so each modality column reads top to bottom as services, enrollment, rate (user 2026-12-28).
  - Everything else from the previous figure revision stays: no shading, no in-image title, "Billed services" / "Services per 1000 FFS beneficiaries" labels, first- and last-year labels only.
- **Merge remote-tracking branch 'origin/main'** (`982753c`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: figures | 2 | 12 | 19 |

### Tests

✅ 179 passed, 0 failed, 0 skipped.

## 2026-12-28 22:47 UTC — 15 commits (`feaf6b2..7250de3`)

### What was done

- **Move the FFR / FFR-CT figure from the supplement (S6) to the main text as Figure 10** (`7bc1822`)
  - The user wants the invasive FFR and FFR-CT rates next to Figures 8 and 9 rather than in the supplement. The figure is now Figure 10 (14 when the comparator maps are switched on), after the ranked CTA-change figure; file stem figure10_ffr_ffrct_rates. Numbering lives in style.FFR_FIG_NUM so the catalog, pipeline manifest and tests agree.
  - No data change; STUDY.md and PENDING.md updated.
- **Figure 1: add resting transthoracic echo (CPT 93303–93308) as a context column** (`7071b51`)
  - A sixth Figure 1 column shows annual volume, FFS enrollment and rate per 1,000 for resting TTE (93303, 93304, 93306, 93307, 93308; 93305 is listed because the user's definition names it but has no rows), so the stress-echo decline can be read against the far larger resting-echo volume (7.76 M → 7.25 M services, rate +6.8%).
  - Resting TTE is a context series only (config.FIG1_CONTEXT), loaded like the comparators and kept out of the modality definitions, market share, Table 1, the Traditional/Advanced totals and the state maps. It appears in the change_summary and national_volume_rates tables after the five modalities; every pinned modality number is unchanged.
  - Figure 1's title drops "Decomposing Procedure Volume" to match the manuscript's new "volume, enrollment and rate trends" wording; the footnote and catalog caption say the column is context, not a sixth modality.
  - Tests: synthetic rows for 93306, loader/config/change-summary/pipeline checks that the column sits after the modalities and nowhere else, and the real-data pin for its +6.8% rate change. STUDY.md documents the column.
  - Run: 2026-12-17_140830_7bc1822-dirty_resting-tte-fig1.
- **Figure 1: resting TTE becomes the leftmost column** (`03ee2b9`)
  - The resting transthoracic echo context column (CPT 93303–93308) now comes first in Figure 1, ahead of the five ischaemic-testing modalities, as the user asked; the comparators (when switched on) stay last.
  - The same order applies to the change_summary and national_volume_rates tables. No number changes; only the row and column order.
  - Tests for the Figure 1 order, the change summary and the pipeline tables updated to the new order; STUDY.md and the test README follow.
- **Renumber the figures: maps follow Figure 1, market share moves last, forest plot becomes S4** (`e686fe6`)
  - Main text now runs: Figure 1 (volume / enrollment / rate), Figures 2–6 (the five modality state maps), Figure 7 (states ranked by change in CTA rate), Figure 8 (CTA / TAVR / CACS / structural CT rates), Figure 9 (invasive FFR and FFR-CT), Figure 10 (modality share by setting, previously Figure 2). The comparator maps, when switched on, follow the modality maps and push the later numbers up by three.
  - Supplement: S1 all-provider density, S2 radiologist density (was S3), S3 cardiologist density (was S4), S4 forest plot (was S2), S5 partial regression, S6 the all-modality state panel (previously an unnumbered composite).
  - Every number now derives from style.py (MAP_FIG_START, RANKED_FIG_NUM, RATE_TRENDS_FIG_NUM, FFR_FIG_NUM, MARKET_SHARE_FIG_NUM), so file stems, in-plot titles, the catalog, the gallery and the PDF stay in step.
  - No analysis change: tables and pinned numbers are untouched. Order set by the user 2026-12-17.
- **Figure 7: say what the dashed line is — the median of the state differences** (`fd65b4b`)
  - The annotation now reads "median of the state differences: +3.81 per 1,000", the x-axis says "absolute difference … 2024 minus 2018", and the catalog caption spells out that each state counts once and that this is not the change in the median state rate (0.87 → 4.20, +3.3). The manuscript's Figure 7 legend says the same. No numbers change.
- **Figure 7: add a key saying the state labels read "2018 rate → 2024 rate"** (`b8c918b`)
  - A falling state such as Wyoming is labelled "0.5 → 0.1" with its stem pointing left, which read as contradictory; the key at the top-left of the axes states the convention. No numbers change.
- **Merge the five state-map figures into one candidate Figure 2 and put S6 on one shared log scale** (`d31c0ec`)
  - New `plot_merged_state_maps` draws all five modalities as rows (A–E) of base year / end year / change maps in one 5 × 3 figure (`figure2_state_maps_all_modalities`), a candidate to replace Figures 2–6 under the journal's 8-display-item limit. Row labels, column headers and colour bars are positioned from the subplot domains read back from the layout, so they line up with the maps (the earlier mock-up stacked PNGs and its labels drifted).
  - Each row keeps its own scales (the two rate maps share one purple scale; the change map has its own diverging scale), because the modalities differ by two orders of magnitude. Grey = no base-year rows, as in Figures 2–6.
  - Figure S6 now uses one colour scale shared by all five maps, log10 of the rate with tick labels in rates per 1,000, so shades are comparable between modalities while the low-rate maps stay readable (a shared linear scale would leave CTA and CMR uniformly pale next to SPECT). Previously each panel had its own scale but only one colour bar was shown, which was misleading.
  - Figures 2–6 are unchanged and still produced; the merged figure is catalogued as "Figure 2 (merged)" until the user decides whether it replaces them (that renumbering would follow separately).
  - Tests cover the shared log scale (same zmin/zmax on every trace, ticks in rate units, zero rates skipped) and the merged layout (15 map traces + grey layers, row labels centred on their row's domain, column headers over the top row, per-row scales and colour-bar positions). The catalog count pin goes from 16 to 17 figures.
- **Figure 2 is now the single state-map figure; Figures 3–6 renumbered; S6 recoloured green** (`8a73458`)
  - The five per-modality map figures (old Figures 2–6) are no longer produced. The merged 5 × 3 figure built in the previous commit is Figure 2, "State utilization rates by modality, 2018 and 2024, and their change" (figure2_state_rate_maps), so the main text has 6 figures + Table 1 = 7 display items (journal limit 8).
  - Everything after it moves up by four: ranked CTA change is Figure 3, the CTA / TAVR / CACS / structural-CT rates Figure 4, FFR / FFR-CT Figure 5, market share Figure 6. All numbers derive from style.MAP_FIG_NUM (was MAP_FIG_START), so stems, titles, captions and the comparator-map numbering (3–5 when switched on) follow.
  - plot_state_maps is removed; plot_one_state_map stays for the comparator maps, which now describe themselves as one row of Figure 2's layout.
  - Figure S6 uses a green sequential scale (style.GREEN_SCALE) instead of purple: it is the one figure on a shared log10 scale across modalities, and a different hue keeps it from being read on Figure 2's per-row purple scales.
  - Tests: catalog count 17 → 12 figures (+ comparators), the interactive-copy check points at the new stem, and the S6 test asserts the green scale. STUDY.md's output table and context-figure numbers updated. READMEs regenerated.
- **Figure S6: wrap the subtitle onto two lines** (`2a5c4c3`)
  - The one-line subtitle explaining the shared green log scale ran off both edges at the figure's 1,400 px width in the first renumbered run; it is now two lines. No data or layout change.
- **Figure 6: name the modalities instead of "Advanced" on the inset axes and footer** (`60ebf08`)
  - The zoom insets now read "CTA + CMR + PET share (%)" and the footer "combined CTA + CMR + PET share"; the Advanced/Traditional group words were dropped from the manuscript by the user on 2026-12-27, so the figure follows.
  - New test asserts no "advanced"/"traditional" text remains in the figure and the new axis label is present.
- **National totals keep unknown-RUCA rows so Figure 1 and Table 1 agree** (`8d6db47`)
  - national_trend now sums every cardiac row of the detail extract; before, it was built from the segment aggregates, which drop providers with unknown RUCA, so Figure 1, every national rate and the change summary were up to 0.1% below Table 1 (2024 CTA 195,944 vs 196,120; CMR 52,829 vs 52,862). STUDY.md said unknown RUCA is dropped from segment analyses only; the code now matches it (user decision 2026-12-27, PENDING item 13).
  - Impact: 2024 CTA 196,120 services (5.90 per 1,000, +277.5% vs +277.9%); 2018 CTA 59,400; CMR 52,862; all other pinned change percentages unchanged to one decimal. Pins in test_real_data updated; a synthetic test asserts the national series equals the full detail total and exceeds the segment total.
  - Manuscript volumes and percentages regenerated from run 2026-12-27_213043_2a5c4c3-dirty_national-trend-all-ruca.
- **Keep manuscript drafts out of the repo; note the uncited references were removed** (`2aed7c6`)
  - docs/drafts/ is ignored: manuscript text is edited in the Google Doc and should not be published with the code.
  - PENDING item 12: records that references 23–27 were deleted on 2026-12-28 at the user's request; the figure-order question stays open.
- **Figures carry no titles or footnotes; grey no-data states; single enrollment panel** (`0db0d9a`)
  - Every figure drops its in-image title, source line and footnote: the manuscript legends now carry them. P values are written "P", spelling is American ("labeled").
  - Figure 1: the shaded areas under the series are gone (the y axes do not start at zero, so the shading exaggerated SPECT's fall); national FFS enrollment is one panel across the row instead of a copy in every column; the rows are labelled "Billed services" and "Services per 1000 FFS beneficiaries"; first/last-year labels sit clear of the line.
  - Figures 2 and S6: every state with no rows for a modality in a year is grey on that panel (Montana and Wyoming for PET were pale blue, which read as a low rate).
  - Figure 4: y axis "Rate per 1000 FFS beneficiaries" (three of the four series are services, not procedures).
  - Figure 5: a dashed marker and note at the 2024 FFR-CT code change (CPT 75580 replaces 0501T/0504T).
  - Figure 6: inset labels use one decimal and no longer overlap the y axis; the "Zoom" inset title is gone.
  - Figures S1-S3: the stats box says "providers" / "radiologists" / "cardiologists" (124 of the 3,223 CTA billers are outside radiology and cardiology). S4 forest plot: plain "IRR  P value" header.
  - Tests updated for the new behaviour (no titles, grey traces on every map panel, the code-change marker). READMEs regenerated.
- **State with no rows in a year has no rate change (missing, not zero)** (`0dc44be`)
  - `rates.rate_deltas` no longer fills a missing year with 0: a state absent from a modality's rows in 2018 or 2024 keeps NaN in `state_rate_change` and is grey on Figure 2's change map, left out of that year's dispersion statistics and out of the ranked CTA chart.
  - Why: an absent state means every provider row was suppressed (fewer than 11 beneficiaries) or there was no program, not zero services; filling 0 counted the 2018 PET and CMR gaps as increases (the manuscript said CMR rose in 49 of 51 and PET in 40 of 49; the measurable counts are 46 of 48 and 33 of 39).
  - Real-data pin added for the per-modality counts; synthetic tests cover the NaN delta and the dispersion row count. STUDY.md records the user decision (2026-12-28). Work from the side chat "Number exposure investigation".
- **Merge remote-tracking branch 'origin/main'** (`7250de3`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: analysis | 1 | 9 | 6 |
| code: core | 4 | 84 | 56 |
| code: db | 1 | 4 | 4 |
| code: figures | 10 | 350 | 243 |
| code: loaders | 2 | 5 | 4 |
| docs | 2 | 69 | 22 |
| repo root | 1 | 3 | 0 |
| tests | 9 | 235 | 44 |

### Impact on the code

- New functions (16): `src/cardiac_imaging/figures/choropleths.py: _geo_domains`, `src/cardiac_imaging/figures/choropleths.py: plot_merged_state_maps`, `src/cardiac_imaging/figures/choropleths.py: shared_log_scale`, `src/cardiac_imaging/figures/decomposition.py: _fmt`, `src/cardiac_imaging/figures/decomposition.py: _series`, `tests/test_analysis.py: _five_modality_rates`, `tests/test_analysis.py: test_all_modalities_panel_shares_one_log_scale`, `tests/test_analysis.py: test_change_summary_places_resting_tte_first_and_comparators_last`, `tests/test_analysis.py: test_market_share_figure_has_no_group_labels`, `tests/test_analysis.py: test_merged_state_maps_rows_align_with_labels`, `tests/test_analysis.py: test_rate_deltas_keep_missing_states_missing_by_default`, `tests/test_analysis.py: test_shared_log_scale_ignores_zero_rates`, `tests/test_analysis.py: test_state_rate_dispersion_leaves_out_states_missing_a_year`, `tests/test_config.py: test_resting_tte_is_a_figure1_context_column_only`, `tests/test_loaders.py: test_fig1_context_loads_resting_tte`, `tests/test_real_data.py: test_state_change_counts_treat_missing_years_as_unmeasurable`
- Removed functions (2): `src/cardiac_imaging/figures/choropleths.py: plot_state_maps`, `tests/test_analysis.py: test_rate_deltas_can_keep_missing_states_missing`

### Tests

✅ 179 passed, 0 failed, 0 skipped.

## 2026-11-18 21:16 UTC — 8 commits (`ad488ef..3c20dc7`)

### What was done

- **Add Figure 13 (states ranked by CTA change) and redraw S5 as a partial-regression plot** (`b2b51ab`)
  - New Figure 13: every state ranked by its 2018→2024 change in CTA services per 1,000 FFS beneficiaries (lollipop, labelled with both years' rates), with a box giving the median, IQR and P90/P10 ratio of state rates in each year. Both requested by the biostatistician (Yudan) to show geographic variation directly rather than through maps alone.
  - New table state_rate_dispersion: median, Q1, Q3, IQR, P10, P90, P90/P10, min, max per modality and year (CTA 2018 P90/P10 9.8 → 2024 4.1; median 0.87 → 4.20 per 1,000).
  - Figure S5 is now the added-variable plot of the count model Δlog CTA ~ Δlog physicians + Δlog FFS: residual vs residual per state, the elasticity as a line through the origin with its HC3 band. The model and its numbers are unchanged (β 0.27, −4.17 to 4.72, p 0.90); the unadjusted Δ rate ~ Δ density slopes stay in workforce_cta_change_models. The partial residuals are added to workforce_cta_change_by_state.
  - Tests: dispersion hand calculation; Frisch–Waugh check that the residual slope equals the model elasticity; catalogue and gallery counts move from 18 to 19 figures. Real-data pins unchanged (9 passed).
- **Ischaemic-testing scope: stress echo, SPECT MPI, CMR code set, comparators switched off** (`7365d79`)
  - Echo is now stress echo (CPT 93350 + 93351); resting TTE 93306–93308 is no longer counted. Decided by the user 2026-11-04 after R1's scope comment and the biostatistics meeting.
  - SPECT confirmed as 78451 + 78452 and relabelled "SPECT MPI".
  - Cardiac MRI = 75557/75561 (morphology + function) plus stress CMR 75559/75563, with the retired 2010 codes 75558/75560/75562/75564 listed as the user specified (no rows). The flow-mapping add-on 75565 is dropped: it was a second line on the same study and 25–31% of the old count. Legends read "Cardiac MRI (stress CMR included)".
  - ICA, TAVR and CACS comparators are switched off (config.INCLUDE_COMPARATORS; CARDIAC_COMPARATORS=1 restores them). Their loaders, maps, catalog entries and tests stay and are skipped cleanly; the ranked CTA-change figure becomes Figure 10 (13 when the comparators are on).
  - Impact, 2018→2024 rate change: stress echo −28.8% (resting TTE was +6.8%), SPECT MPI −25.6%, CTA +277.9%, CMR +150.9% (was +173.6%), PET +81.8%. Advanced share of the five modalities is 27.0% in 2024 (was 6.0% with resting TTE in the denominator). All density IRRs, Table 1 CTA shares and the change-on-change models are unchanged.
  - change_summary no longer drops categories outside the Figure 1 order; the empty comparator frame is kept out of the Figure 1 trend so dtypes stay numeric.
  - Tests: new code-set invariants, comparator-off loader test, label updates in the synthetic data; real-data change-summary pin re-set to the approved numbers. PENDING item 10 records the decision and closes item 2; STUDY.md definitions and figure list updated.
- **Figure 8: CTA, TAVR and CACS national rates on one axis; density figures move to the supplement** (`9c7a5d6`)
  - New Figure 8 plots national services per 1,000 FFS beneficiaries by year for cardiac CTA, TAVR and standalone coronary calcium score on a single axis (table cta_tavr_cacs_rates). TAVR and CACS are loaded for this figure even though the comparator maps stay switched off. CTA 1.56→5.90, TAVR 1.71→2.94, CACS 0.47→3.10 per 1,000, 2018→2024.
  - The density figures move to the supplement, as the user asked: all-provider NB fit becomes S1, the IRR forest plot S2, the radiologist and cardiologist fits S3 and S4. The former S3/S4 whole-workforce figures are dropped; their numbers stay in workforce_density_by_year.
  - The ranked CTA-change figure is now Figure 9 (13 when the comparator maps are on).
  - Catalog, pipeline manifest, gallery and schema text, STUDY.md figure list, app tests and the figure-count pins follow the new numbering; a unit test covers the new figure. Real-data pins unchanged (9 passed); 15 figures per run.
- **Tone down the Figure 2 "market share" wording** (`c2ae9d3`)
  - Figure 2 is now titled "Relative Distribution of the Five Studied Modalities by Practice Setting", with the y-axis and footnote saying share of the five modalities' combined volume. R2 #3 read "market share" and "advanced modalities are 1–4% of total volume" as claims about all cardiac imaging, which the five-code denominator cannot support.
  - Catalog title/caption and the pipeline manifest line follow; the table name national_market_share is unchanged so existing runs stay comparable.
- **Figure 8 plots TAVR procedures and adds structural cardiac CT; new Figure S6 for invasive FFR and FFR-CT** (`9710aae`)
  - TAVR is now plotted as procedures (services ÷ 2) because both heart-team physicians bill the same code: cardiology and cardiac/thoracic/vascular/general surgery each bill ~49% of services every year (2024: 48,306 vs 47,862 of 97,814). The split behind the ÷ 2 is written to every run as tables/tavr_cosurgeon_check.csv so a reviewer can check it.
  - Figure 8 gains cardiac structural CT (CPT 75572, the non-coronary code a TAVR-planning CT may be billed under instead of 75574): 18,430 → 57,691 services 2018→2024, i.e. 0.49 → 1.74 per 1,000 FFS, against CTA 1.56 → 5.90.
  - New supplementary Figure S6: invasive FFR (93571, 1.21 → 1.11 per 1,000) and FFR-CT (0501T + 0504T, then the Category I code 75580 from 2024; 0.01 → 0.69 per 1,000), following the code definitions of Cohen et al.'s 2010–2022 trends paper. Table ffr_rates.csv.
  - None of the new series enter the imaging totals, Table 1, market share or the models; all pinned real-data numbers are unchanged. Config documents the codes and the 2026-11-11 decision; STUDY.md and PENDING.md updated.
  - Tests: config disjointness, services-to-procedures, both figures, the co-surgeon split, FFR-CT code switch in the synthetic data, pipeline tables, and real-data pins for every new series.
- **Figure S6: say explicitly that FFR-CT is the series most affected by CMS small-cell suppression** (`55444bf`)
  - The footnote on Figure S6 and its catalog caption now state that CMS suppresses every provider–code row with fewer than 11 beneficiaries, that FFR-CT is the lowest-volume series in the study and the most affected, and that its rates are therefore a lower bound shown as context only.
  - No data or model change; the figure's numbers are identical.
- **Figure 8: call the 75571 series "paid calcium-score claims", not "calcium scoring"** (`eac5168`)
  - Medicare has no national coverage determination for coronary artery calcium scoring, so a paid 75571 line is a scan billed to Part B and paid under local contractor policy, usually with a diagnostic indication. Denied, ABN-billed and self-pay scans never appear, so the series is a lower bound on use and is now labelled as paid claims on the figure line, in the figure footnote and in the gallery caption.
  - No data change.
- **Merge remote-tracking branch 'origin/main'** (`3c20dc7`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: analysis | 3 | 59 | 2 |
| code: core | 4 | 151 | 68 |
| code: db | 2 | 8 | 8 |
| code: figures | 10 | 279 | 96 |
| code: loaders | 2 | 44 | 6 |
| code: reporting | 1 | 1 | 1 |
| docs | 2 | 65 | 34 |
| tests | 9 | 219 | 42 |

### Impact on the code

- New functions (20): `src/cardiac_imaging/analysis/change.py: partial_regression_frame`, `src/cardiac_imaging/analysis/rates.py: services_to_procedures`, `src/cardiac_imaging/analysis/rates.py: state_rate_dispersion`, `src/cardiac_imaging/figures/change.py: plot_change_partial_regression`, `src/cardiac_imaging/figures/ranked_change.py: plot_ranked_state_change`, `src/cardiac_imaging/figures/rate_trends.py: plot_ffr_trends`, `src/cardiac_imaging/figures/rate_trends.py: plot_rate_trends`, `src/cardiac_imaging/loaders/claims.py: tavr_cosurgeon_split`, `src/cardiac_imaging/pipeline.py: step_rate_trends`, `src/cardiac_imaging/style.py: display_label`, `tests/test_analysis.py: test_ffr_figure_draws_both_series`, `tests/test_analysis.py: test_partial_regression_frame_matches_count_model`, `tests/test_analysis.py: test_rate_trends_draws_one_line_per_procedure`, `tests/test_analysis.py: test_services_to_procedures_halves_tavr_only`, `tests/test_analysis.py: test_state_rate_dispersion_hand_calculation`, `tests/test_config.py: test_context_series_codes_stay_out_of_the_imaging_totals`, `tests/test_loaders.py: test_context_series_load_and_ffrct_code_switch`, `tests/test_loaders.py: test_load_comparators_off_by_default`, `tests/test_loaders.py: test_tavr_cosurgeon_split`, `tests/test_real_data.py: test_tavr_procedures_and_context_series`
- Removed functions (1): `src/cardiac_imaging/figures/change.py: plot_change_on_change`

### Tests

✅ 171 passed, 0 failed, 0 skipped.

## 2026-11-03 02:22 UTC — 4 commits (`2db5206..ca928ef`)

### What was done

- **Add coronary artery calcium score (CACS, 75571) to Figure 1 and as a state map (Figure 12)** (`a538e15`)
  - CACS is a third comparator next to ICA and TAVR: a Figure 1 column and a 2018 / 2023 / change state map. Kept out of the imaging-modality definitions, so market share, Table 1 and the Advanced totals are unchanged.
  - CACS nationally: 17,982 -> 75,645 services; rate per 1,000 FFS 0.47 -> 2.25 (+374%). Sparse coverage: 12 states have no rows in 2018 and ME, NH, VT none in 2023 (none or suppressed).
  - Comparator maps now grey every state without data in a panel (either year), with the states named in a wrapped footnote; imaging maps (Figures 3-7) are unchanged.
  - Tests (synthetic CACS rows with a state missing in 2023), real-data pin, STUDY.md. Run 2026-11-02_172036_b189d71-dirty_cacs-figure1-and-map.
- **Add 2024: it replaces 2023 as the end year, with the CMS AB 14 state denominator** (`34b0628`)
  - The study window is now 2018–2024 (END_YEAR and GV_YEAR = 2024, decided by the user on 2026-11-02). Every figure, map, model, table name and caption takes its years from config, so nothing hard-codes 2023 any more.
  - 2024 claims: the CMS R26 file (PHY_R26_P05_V10_D24_Prov_Svc.csv, 9,781,673 rows) is converted to Parquet and joins the claims view, now 68,635,378 rows.
  - 2024 denominator: CMS Program Statistics table MDCR ENROLL AB 14 (US 33,229,645). KFF's 2024 figure is an earlier data vintage, 0.05–0.15% lower in every state; KFF matches the 2018 and 2023 denominators to the person (NV and SC differ by 1 in 2023), so those stay as they were.
  - One header-based enrollment parser replaces the two per-year ones; build_database.py picks up every 'original medicare enrollment <year>.xlsx' it finds, so state_ffs_enrollment now holds 2018, 2023 and 2024.
  - Impact on the published numbers (2018→2024, with 2018→2023 in brackets): rate change Echo +6.8% (+4.1%), SPECT −25.6% (−21.0%), CTA +277.9% (+199.4%), MRI +173.6% (+122.9%), PET +81.8% (+55.4%), ICA −15.3% (−14.8%), TAVR +72.3% (+61.6%), CACS +554.1% (+374.4%). Adjusted density IRR: all providers 1.157 (1.188), radiologists 1.230 (1.231), cardiologists 1.080 (1.157; 50 states now, only WY lacks a cardiologist CTA biller). Table 1 CTA: radiology 58.3%, cardiology 37.6%. The real-data pins are updated to these values.
  - Run 2026-11-02_205457_a538e15-dirty_end-year-2024 (GitHub release verified). Docs: STUDY.md, PENDING.md (Resolved 9), NEW_LAPTOP.md and setup_laptop.sh describe the 2024 files and how to name them.
- **docs: record the 2024 end-year and denominator decision in PENDING** (`a05fdd8`)
  - Moves item 9 to Resolved: 2024 replaces 2023 as the end year, with the CMS state denominator.
  - Records the denominator checks: 2018 and 2023 equal KFF's re-publication in all 51 states; KFF 2024 is 0.05–0.15% lower in every state (an earlier data vintage), and the CMS Monthly Enrollment annual rows equal the AB 14 workbook, so the loader keeps AB 14 as the user confirmed.
  - Lists the 2018→2024 vs 2018→2023 impact on the headline rates and density IRRs for the reader of the work log.
- **Merge remote-tracking branch 'origin/main'** (`ca928ef`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: analysis | 3 | 7 | 7 |
| code: core | 4 | 64 | 54 |
| code: db | 3 | 21 | 21 |
| code: figures | 6 | 80 | 49 |
| code: loaders | 3 | 42 | 25 |
| code: reporting | 3 | 10 | 7 |
| docs | 3 | 54 | 24 |
| repo root | 1 | 2 | 2 |
| scripts | 4 | 21 | 10 |
| tests | 8 | 149 | 88 |

### Impact on the code

- New functions (11): `scripts/build_database.py: enrollment_workbooks`, `src/cardiac_imaging/loaders/enrollment.py: enrollment_sheet`, `src/cardiac_imaging/loaders/enrollment.py: find_ffs_column`, `src/cardiac_imaging/loaders/enrollment.py: parse_enrollment`, `tests/test_analysis.py: test_comparator_map_greys_every_panel_without_data`, `tests/test_loaders.py: _raw_ab2`, `tests/test_loaders.py: test_enrollment_sheet_prefers_ab14`, `tests/test_loaders.py: test_parse_enrollment_ab14_layout_with_extra_columns`, `tests/test_loaders.py: test_parse_enrollment_ab2_layout`, `tests/test_loaders.py: test_parse_enrollment_ignores_title_in_first_column`, `tests/test_loaders.py: test_parse_enrollment_without_known_header_fails`
- Removed functions (5): `src/cardiac_imaging/loaders/enrollment.py: parse_enrollment_2018`, `src/cardiac_imaging/loaders/enrollment.py: parse_enrollment_2023`, `tests/test_loaders.py: _raw_2023`, `tests/test_loaders.py: test_parse_enrollment_2018_with_extra_columns`, `tests/test_loaders.py: test_parse_enrollment_2023`

### Tests

✅ 162 passed, 0 failed, 0 skipped.

## 2026-10-26 15:52 UTC — 3 commits (`4c05f61..b189d71`)

### What was done

- **Remove Figure S3 (density sensitivity forest plot)** (`6a9f67a`)
  - Removed at the user's request: the forest plot was hard to read. Figures S4-S6 show the same sensitivity analysis as scatter plots. The density_sensitivity_workforce table is kept (run page, Results).
  - STUDY.md outputs table now lists Figures S4-S6. Run 2026-10-26_113538_14c3944-dirty_remove-figure-S3.
- **Renumber supplement: workforce figures S4-S6 become S3-S5** (`65eb0f3`)
  - After removing the S3 forest plot, the workforce density figures are renumbered so the supplement runs S1-S5 without a gap: S3 = 2023 density, S4 = 2018 density, S5 = change-on-change 2018-2023.
  - File names, titles, catalog labels, pipeline, tests and STUDY.md updated. Run 2026-10-26_114718_6a9f67a-dirty_renumber-supplement.
- **Merge remote-tracking branch 'origin/main'** (`b189d71`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: core | 1 | 6 | 8 |
| code: figures | 4 | 8 | 73 |
| docs | 1 | 5 | 4 |
| tests | 6 | 10 | 10 |

### Impact on the code

- Removed functions (1): `src/cardiac_imaging/figures/forest.py: plot_sensitivity_forest`

### Tests

✅ 158 passed, 0 failed, 0 skipped.

## 2026-10-26 15:29 UTC — 3 commits (`7295757..14c3944`)

### What was done

- **Add Figures S4 and S5: radiologist + cardiologist density vs CTA rate, 2023 and 2018** (`f181cdf`)
  - Same layout as Figure S2, with the x-axis replaced by all unique radiologists + cardiologists billing any Part B service per 100,000 FFS beneficiaries (not selected by CTA billing). S4 is 2023, S5 is 2018, each with that year's claims, state FFS enrollment and age/sex covariates.
  - 2023: adjusted IRR 1.005 per +1 per 100k (1.37 per SD, 1.18-1.61), 60,976 physicians. 2018: 1.004 (1.24 per SD, 1.02-1.51, p=0.03), 57,343 physicians. Two cross-sections, not a within-state change.
  - The workforce loader takes a year; new table workforce_density_by_year; synthetic data gains 2018 covariates; tests and real-data pins. Run 2026-10-26_110728_5275a66-dirty_workforce-density-2018-2023.
- **Add Figure S6: change in workforce density vs change in CTA rate by state, 2018→2023** (`fef605d`)
  - Change-on-change test of whether states that gained radiologists/cardiologists also gained CTA use: Δ CTA rate per 1,000 FFS vs Δ physicians per 100,000 FFS, OLS with robust (HC3) SEs, with and without DC and MN.
  - Result as plotted: slope 0.038 (0.013-0.063), p=0.003; Spearman 0.51. But both axes share the FFS denominator, which fell ~11% in the median state while physician counts rose only ~4%, so the density change mostly reflects the shrinking denominator.
  - Count model that removes this (Δlog CTA ~ Δlog physicians + Δlog FFS): elasticity 1.10 (-2.18 to 4.37), p=0.51, so the change data neither support nor rule out workforce growth driving CTA growth. Shown on the figure.
  - New analysis.change module, figures.change, tables workforce_cta_change_by_state / _models; tests (including a synthetic recovery test) and real-data pins. Run 2026-10-26_112125_f181cdf-dirty_workforce-change-2018-2023.
- **Merge remote-tracking branch 'origin/main'** (`14c3944`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: analysis | 2 | 91 | 0 |
| code: core | 1 | 37 | 2 |
| code: db | 1 | 5 | 5 |
| code: figures | 3 | 90 | 0 |
| code: loaders | 2 | 16 | 11 |
| docs | 1 | 6 | 0 |
| tests | 8 | 75 | 5 |

### Impact on the code

- New functions (14): `src/cardiac_imaging/analysis/change.py: _coef`, `src/cardiac_imaging/analysis/change.py: _ols`, `src/cardiac_imaging/analysis/change.py: change_frame`, `src/cardiac_imaging/analysis/change.py: change_results_table`, `src/cardiac_imaging/analysis/change.py: fit_change_models`, `src/cardiac_imaging/figures/change.py: _p`, `src/cardiac_imaging/figures/change.py: plot_change_on_change`, `src/cardiac_imaging/loaders/providers.py: _workforce_where`, `tests/test_analysis.py: _wf`, `tests/test_analysis.py: test_change_count_model_recovers_elasticity`, `tests/test_analysis.py: test_change_frame_computes_state_changes`, `tests/test_loaders.py: test_workforce_density_frames_for_2018`, `tests/test_real_data.py: test_workforce_change_models`, `tests/test_real_data.py: test_workforce_density_by_year`

### Tests

✅ 158 passed, 0 failed, 0 skipped.

## 2026-10-26 14:49 UTC — 2 commits (`a72bbab..5275a66`)

### What was done

- **Show the workforce sensitivity table on the run page** (`fc91686`)
  - The density sensitivity table was only listed as a CSV download, so it could not be viewed on the run page. It now appears under Results, right after the original density models.
- **Merge remote-tracking branch 'origin/main'** (`5275a66`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: reporting | 1 | 2 | 0 |
| tests | 1 | 1 | 0 |

### Tests

✅ 155 passed, 0 failed, 0 skipped.

## 2026-10-26 14:29 UTC — 3 commits (`a5f7aea..748095c`)

### What was done

- **Sensitivity analysis for the provider-density models: whole-workforce exposure** (`124df83`)
  - Reviewer R2 says Figure 8/S1/S2 are circular: the exposure counts only NPIs that billed CTA, so total CTAs = billers x CTAs per biller links exposure and outcome by construction.
  - New post hoc sensitivity: same NB models (offset log FFS, age/sex adjusted) with the exposure replaced by all radiologists/cardiologists billing any Part B service in 2023 per 100,000 FFS. Membership no longer depends on CTA.
  - Result: the association holds. Adjusted IRR per +1 SD of density: all 1.66 (1.49-1.84) original vs 1.37 (1.18-1.61) workforce; radiology 1.44 vs 1.31; cardiology 1.32 vs 1.44. Unchanged without DC and Minnesota.
  - New table density_sensitivity_workforce (per +1 per 100k and per +1 SD); tests; real-data pins for the new IRRs; STUDY.md. Run 2026-10-26_093645_bb6724d-dirty_workforce-density-sensitivity.
- **Add Supplemental Figure S3: density sensitivity forest plot** (`5027b71`)
  - New forest plot comparing adjusted density IRRs (per +1 SD) for the original CTA-biller exposure and the whole radiology/cardiology workforce exposure, for all providers, radiologists and cardiologists.
  - Makes the response to R2's circularity concern visible as its own figure: all three IRRs stay above 1.
  - Catalog entry, pipeline wiring, figure counts in tests, STUDY.md. Run 2026-10-26_102439_124df83-dirty_figure-S3-sensitivity.
- **Merge remote-tracking branch 'origin/main'** (`748095c`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: analysis | 2 | 6 | 0 |
| code: core | 2 | 33 | 0 |
| code: db | 1 | 5 | 5 |
| code: figures | 3 | 67 | 2 |
| code: loaders | 2 | 53 | 2 |
| docs | 1 | 5 | 0 |
| tests | 7 | 51 | 4 |

### Impact on the code

- New functions (9): `src/cardiac_imaging/analysis/nb_models.py: irr_per_sd`, `src/cardiac_imaging/figures/forest.py: plot_sensitivity_forest`, `src/cardiac_imaging/loaders/providers.py: load_workforce_density_frames`, `src/cardiac_imaging/loaders/providers.py: national_workforce_counts`, `src/cardiac_imaging/pipeline.py: step_workforce_sensitivity`, `tests/test_analysis.py: test_irr_per_sd_rescales_point_and_ci`, `tests/test_loaders.py: test_national_workforce_counts`, `tests/test_loaders.py: test_workforce_density_frames_count_whole_specialties`, `tests/test_real_data.py: test_workforce_sensitivity_irrs`

### Tests

✅ 155 passed, 0 failed, 0 skipped.

## 2026-10-25 15:31 UTC — 2 commits (`5b9da6e..bb6724d`)

### What was done

- **Add TAVR to Figure 1 and as a new state map (Figure 11)** (`122c1e6`)
  - TAVR (CPT 33361–33366) is a second comparator procedure next to ICA: a Figure 1 column and its own state map, same layout as Figures 3–7. Kept out of the imaging definitions; imaging numbers are unchanged.
  - ICA and TAVR now share one code path (config.COMPARATORS, load_comparators, step_comparator_maps).
  - TAVR is usually billed by two co-surgeons (49% cardiology / 49% cardiac-thoracic surgery every year), so services ≈ 2 × procedures; stated on both figures and in STUDY.md.
  - Comparator maps no longer treat a state with no base-year rows as zero: Wyoming has no TAVR rows in 2018 (none or suppressed) and is shown grey with no change, instead of a false increase.
  - TAVR nationally: 64,891 → 92,986 services (+43.3%); rate per 1,000 FFS beneficiaries 1.71 → 2.76 (+61.6%).
  - Tests for comparators, missing-state deltas and the map footnote; real-data pin gains the TAVR row. Figures: run 2026-10-24_175530_edf94e1-dirty_tavr-figure1-and-map.
- **Merge remote-tracking branch 'origin/main'** (`bb6724d`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: analysis | 2 | 10 | 4 |
| code: core | 4 | 33 | 24 |
| code: db | 1 | 7 | 7 |
| code: figures | 4 | 51 | 19 |
| code: loaders | 2 | 22 | 12 |
| docs | 1 | 7 | 2 |
| tests | 8 | 50 | 21 |

### Impact on the code

- New functions (8): `src/cardiac_imaging/figures/choropleths.py: plot_comparator_state_maps`, `src/cardiac_imaging/loaders/claims.py: comparator_trend`, `src/cardiac_imaging/loaders/claims.py: load_comparator_detail`, `src/cardiac_imaging/loaders/claims.py: load_comparators`, `src/cardiac_imaging/pipeline.py: step_comparator_maps`, `tests/test_analysis.py: test_comparator_map_notes_states_without_base_year`, `tests/test_analysis.py: test_rate_deltas_can_keep_missing_states_missing`, `tests/test_loaders.py: test_load_comparators_and_trend`
- Removed functions (5): `src/cardiac_imaging/figures/choropleths.py: plot_ica_state_maps`, `src/cardiac_imaging/loaders/claims.py: ica_trend`, `src/cardiac_imaging/loaders/claims.py: load_ica_detail`, `src/cardiac_imaging/pipeline.py: step_ica_map`, `tests/test_loaders.py: test_load_ica_detail_and_trend`

### Tests

✅ 152 passed, 0 failed, 0 skipped.

## 2026-10-24 21:38 UTC — 4 commits (`b29719a..edf94e1`)

### What was done

- **Register hypotheses H1-H7 and add the H1 MA-selection analysis plan** (`a9af40c`)
  - Added docs/hypotheses/registry.json: seven numbered hypotheses (H1-H7) from the adjacent-dataset research, each with direction, linked public dataset, design and main threat. All are post hoc relative to the main study.
  - consolidate_hypotheses.py now renders the registry as a "Registered hypotheses" section at the top of HYPOTHESES.md, so hand-curated entries survive regeneration; tested in tests/test_scripts.py.
  - Added docs/hypotheses/H1_ma_selection.md, a draft (unlocked) pre-registered plan testing whether Medicare Advantage growth inflates FFS cardiac imaging rates, using GV PUF columns already in the database.
  - PENDING.md: new item 7 (the paper's denominator is 12-16% larger than the GV PUF's FFS Part A & B count, which may deflate 2023 rates by ~4.3%) and item 8 (approve and lock the H1 plan).
  - Regenerating the log also pulled in six existing chart discussions from the local app.
- **Count PET/CT perfusion codes (78430/78431) as Cardiac PET** (`8be88fb`)
  - Cardiac PET is now 78491, 78492, 78430, 78431. CPT 2020 moved PET perfusion done with concurrent CT to 78430/78431, so counting only 78491/78492 made PET look like it was disappearing.
  - Impact: 2023 PET services 98,752 → 234,098; 2018→2023 PET rate change −34.4% → +55.4%; Advanced share of 2023 services 3.6% → 5.1%. CTA models, Table 1 CTA shares and other modalities are unchanged.
  - Still excluded: 78432/78433 (perfusion + metabolic), 78429/78459 (metabolic), 78434 (blood-flow add-on).
  - Real-data PET pin updated; new config test; STUDY.md definitions and PENDING item 1 resolved. Figures: run 2026-10-24_162154_a9af40c-dirty_pet-codes-78430-78431.
- **Add invasive coronary angiography to Figure 1 and as a new state map (Figure 10)** (`5947fb4`)
  - Invasive coronary angiography (ICA, CPT 93454–93461) is a comparator, not an imaging modality, so it is kept out of the modality definitions: market share, Table 1, Traditional/Advanced totals and the state summary stay imaging-only.
  - Figure 1 has a sixth column for ICA. Figure 10 is an ICA state map with the same layout as Figures 3–7 (2018 / 2023 / change). New table ica_state_rates; change_summary gains an ICA row.
  - ICA nationally: 734,826 → 555,168 services (−24.4%); rate per 1,000 FFS beneficiaries 19.34 → 16.48 (−14.8%). Imaging numbers are unchanged.
  - Tests: ICA loader, change summary ordering, pipeline outputs; synthetic data has ICA rows; real-data pin gains the ICA row. Figures: run 2026-10-24_172521_8be88fb-dirty_ica-figure1-and-map.
- **Merge remote-tracking branch 'origin/main'** (`edf94e1`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: analysis | 2 | 5 | 5 |
| code: core | 4 | 37 | 5 |
| code: db | 1 | 8 | 8 |
| code: figures | 4 | 109 | 72 |
| code: loaders | 2 | 26 | 0 |
| docs | 6 | 362 | 29 |
| repo root | 1 | 1 | 0 |
| scripts | 2 | 28 | 3 |
| tests | 9 | 80 | 11 |

### Impact on the code

- New functions (12): `scripts/consolidate_hypotheses.py: load_registry`, `scripts/consolidate_hypotheses.py: render_registry`, `src/cardiac_imaging/figures/choropleths.py: map_stem`, `src/cardiac_imaging/figures/choropleths.py: plot_ica_state_maps`, `src/cardiac_imaging/figures/choropleths.py: plot_one_state_map`, `src/cardiac_imaging/loaders/claims.py: ica_trend`, `src/cardiac_imaging/loaders/claims.py: load_ica_detail`, `src/cardiac_imaging/pipeline.py: step_ica_map`, `tests/test_analysis.py: test_change_summary_adds_ica_after_imaging_modalities`, `tests/test_config.py: test_pet_codes_are_perfusion_pet_with_and_without_ct`, `tests/test_loaders.py: test_load_ica_detail_and_trend`, `tests/test_scripts.py: test_consolidate_hypotheses_registry`

### Tests

✅ 150 passed, 0 failed, 0 skipped.

## 2026-10-24 13:39 UTC — 1 commit (`46d4dab..e238aea`)

### What was done

- **Sync runs between laptops and verify every GitHub release** (`e238aea`)
  - reporting/sync.py: verify_release (every file present and non-empty, notes match the manifest), publish_reliably (publish, verify, repair, retry; failures kept as publish_error until the next sync), and a two-way sync (upload missing, download the other laptop's runs, newest label wins).
  - publish_run repairs partial releases (uploads only missing files, refreshes notes) instead of failing on "release exists"; clearing a label is now timestamped.
  - Every finished run publishes reliably and says whether GitHub is verified.
  - scripts/sync_runs.py: sync / --dry-run / --check / optional LaunchAgent schedule.
  - App: background sync on start (CARDIAC_SYNC_ON_START), "Sync now" button, "GitHub copy incomplete" notice, POST /api/sync.
  - CI: release-check.yml + scripts/check_releases.py check every run release on tag push and daily.
  - Tests (tests/test_sync.py) and docs (NEW_LAPTOP.md, CLAUDE.md, .env.example).

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| automation | 2 | 30 | 0 |
| code: app | 2 | 34 | 5 |
| code: core | 1 | 2 | 0 |
| code: reporting | 5 | 268 | 30 |
| docs | 1 | 23 | 0 |
| repo root | 3 | 6 | 1 |
| scripts | 4 | 202 | 0 |
| tests | 6 | 330 | 2 |

### Impact on the code

- New functions (41): `scripts/check_releases.py: check`, `scripts/check_releases.py: gh_json`, `scripts/check_releases.py: main`, `scripts/check_releases.py: problems_for`, `scripts/check_releases.py: repo_slug`, `scripts/sync_runs.py: install_schedule`, `scripts/sync_runs.py: main`, `scripts/sync_runs.py: plist_text`, `scripts/sync_runs.py: uninstall_schedule`, `src/cardiac_imaging/app/server.py: run_sync`, `src/cardiac_imaging/reporting/publish.py: _build_assets`, `src/cardiac_imaging/reporting/publish.py: expected_assets`, `src/cardiac_imaging/reporting/publish.py: record_from_body`, `src/cardiac_imaging/reporting/publish.py: release_info`, `src/cardiac_imaging/reporting/sync.py: _newer`, `src/cardiac_imaging/reporting/sync.py: _set_publish_error`, `src/cardiac_imaging/reporting/sync.py: publish_reliably`, `src/cardiac_imaging/reporting/sync.py: summarize`, `src/cardiac_imaging/reporting/sync.py: sync`, `src/cardiac_imaging/reporting/sync.py: verify_release`, `tests/test_sync.py: load`, `tests/test_sync.py: make_run`, `tests/test_sync.py: no_rebuild`, `tests/test_sync.py: release_for`, `tests/test_sync.py: runs` …

### Tests

✅ 146 passed, 0 failed, 0 skipped.

## 2026-10-24 12:39 UTC — 4 commits (`bca10d2..638101d`)

### What was done

- **Run page: summary at the top, development details in a bottom tab** (`5173be2`)
  - Each run page opens with its plain-English summary and a collapsible 'What changed & impact' (matching the main page).
  - Run details (code snapshot, data, versions), pipeline steps and files move into a collapsed Development tab at the bottom; the nav link and #details/#steps/#files links open it.
- **Two-tone landing page with run labels; run-page polish; second-laptop setup script** (`9d8cc02`)
  - Landing page redesigned for fast use: navy app bar, search, filter chips with counts (Active, Success, Failure, Needs review, Unlabeled, Archived, All), a compact run list beside the selected run's summary, headline IRRs, what changed / impact and actions; keyboard ↑/↓, Enter, /.
  - Runs can be marked Success, Failure, Needs review or Archived (POST /api/label). Labels are stored in the run's manifest and, for published runs, in its GitHub release notes so the other laptop sees them; archived runs are hidden from the default view.
  - Run pages share the navy/teal palette (navy header band) and show each figure's label and title above the chart.
  - scripts/setup_laptop.sh sets up another Mac end to end (tools check, clone outside iCloud, ~/jupyter-env, hooks, finds the data and writes per-laptop paths to .env, builds the database, runs tests incl. real-data checks, fetches run history, Claude login hints, opens the app). docs/NEW_LAPTOP.md explains it and what syncs.
  - Every command now reads the repo's .env (config.load_dotenv) so data paths can differ per laptop; ~ is expanded in path settings.
  - 8 new tests (130 total).
- **Add study protocol summary and pending-items tracker; link both from CLAUDE.md** (`525250e`)
  - docs/STUDY.md records the study as coded: question, design, data sources, HCPCS definitions, rate and density definitions, the NB2 models, the figure-to-manuscript map, known data limitations and the rules for writing the manuscript.
  - docs/PENDING.md tracks open decisions for the user, starting with the Cardiac PET code set, which misses the PET/CT codes (78429-78434) introduced in 2020, so PET looks like it halves after 2019.
  - CLAUDE.md now loads both files in every session and tells Claude to log new user decisions in PENDING.md.
  - Impact: documentation only; no analysis code, definitions or outputs change.
- **Merge remote-tracking branch 'origin/main'** (`638101d`)

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: app | 1 | 11 | 1 |
| code: core | 2 | 24 | 3 |
| code: reporting | 5 | 233 | 108 |
| docs | 3 | 202 | 0 |
| repo root | 2 | 9 | 1 |
| scripts | 3 | 163 | 1 |
| tests | 4 | 104 | 1 |

### Impact on the code

- New functions (12): `src/cardiac_imaging/config.py: load_dotenv`, `src/cardiac_imaging/reporting/gallery.py: development_html`, `src/cardiac_imaging/reporting/gallery.py: summary_html`, `src/cardiac_imaging/reporting/run_store.py: set_label`, `tests/test_app.py: test_server_label_endpoint`, `tests/test_config.py: test_load_dotenv_fills_unset_vars_only`, `tests/test_config.py: test_setup_script_is_valid_bash_and_documents_steps`, `tests/test_reporting.py: test_figure_title_above_chart`, `tests/test_reporting.py: test_gallery_layout_summary_top_development_bottom`, `tests/test_reporting.py: test_label_travels_to_github_notes_and_index`, `tests/test_reporting.py: test_landing_page_structure`, `tests/test_reporting.py: test_set_label_store_clear_and_validate`

### Tests

✅ 130 passed, 0 failed, 0 skipped.

## 2026-10-24 12:11 UTC — 1 commit (`40d1fc7..feff14e`)

### What was done

- **Discuss: live chat via the Claude app's Claude Code, Markdown replies, hand-off to the Claude app** (`feff14e`)
  - Live chat works without installing anything: when `claude` isn't on PATH the app uses the Claude Code copy bundled with the Claude desktop app, checks its login, and otherwise shows the exact one-time `auth login` command (no restart needed afterwards).
  - Fixed a hang: CLI calls inherited the server's open stdin and waited until the timeout (20 s on every page load, and every chat message); they now get stdin=/dev/null.
  - Chat messages render Markdown (headings, bold/italic, inline and fenced code, nested lists, links, quotes, tables, rules) via a new escape-first renderer, app/markdown.py — raw HTML and javascript: links can't execute.
  - "Continue in Claude app" button hands a discussion to the Claude desktop app (`claude --desktop --resume`, run under a pseudo-terminal) so it stays in the session sidebar; later panel messages continue on a fork so the two never interleave.
  - 22 new tests (122 total, 92% coverage): renderer elements and injection cases, CLI discovery/login, stdin handling, hand-off and fork behaviour, server endpoints.

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: app | 4 | 275 | 17 |
| code: reporting | 1 | 29 | 5 |
| tests | 3 | 244 | 4 |

### Impact on the code

- New functions (35): `src/cardiac_imaging/app/chat.py: _open_desktop`, `src/cardiac_imaging/app/chat.py: _version_key`, `src/cardiac_imaging/app/chat.py: claude_binary`, `src/cardiac_imaging/app/chat.py: claude_logged_in`, `src/cardiac_imaging/app/chat.py: open_in_claude_app`, `src/cardiac_imaging/app/chat.py: setup_hint`, `src/cardiac_imaging/app/chat.py: with_html`, `src/cardiac_imaging/app/markdown.py: _cells`, `src/cardiac_imaging/app/markdown.py: _emphasis`, `src/cardiac_imaging/app/markdown.py: _inline`, `src/cardiac_imaging/app/markdown.py: _list_html`, `src/cardiac_imaging/app/markdown.py: render`, `tests/test_app.py: _claude_code_conv`, `tests/test_app.py: test_claude_binary_prefers_path_then_newest_bundled`, `tests/test_app.py: test_claude_code_backend_unavailable_when_logged_out`, `tests/test_app.py: test_claude_logged_in_reads_auth_status`, `tests/test_app.py: test_cli_calls_never_inherit_stdin`, `tests/test_app.py: test_open_desktop_uses_pty_and_no_stdin`, `tests/test_app.py: test_open_in_claude_app_errors`, `tests/test_app.py: test_open_in_claude_app_hands_off_and_follow_ups_fork`, `tests/test_app.py: test_server_open_in_app_endpoint`, `tests/test_app.py: test_setup_hint_when_bundled_cli_not_logged_in`, `tests/test_markdown.py: test_blockquote_and_rule`, `tests/test_markdown.py: test_code_block_is_escaped_and_tagged`, `tests/test_markdown.py: test_empty_and_none` …

### Tests

✅ 122 passed, 0 failed, 0 skipped.

## 2026-10-24 10:53 UTC — 1 commit (`ca9e052..b878a1b`)

### What was done

- **Add physician-scientist role to the Claude Code instructions** (`b878a1b`)
  - CLAUDE.md now opens with a Role section: senior physician-scientist and data researcher persona for every Claude Code session in this repo.
  - It sets how analyses are run (pre-specified hypotheses and outcomes, data profiling before modelling, effect sizes with CIs, sensitivity analyses by default) and how results are communicated.
  - Impact: instructions only; no analysis code, data definitions or outputs change.

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| code: app | 1 | 17 | 2 |
| repo root | 1 | 49 | 0 |
| tests | 1 | 23 | 1 |

### Tests

❌ 99 passed, 1 failed, 0 skipped.

## 2026-10-24 09:57 UTC — 4 commits (`2bb9222..28424d2`)

### What was done

- **Simple results page with restore, zoomable charts, chart discussions, tests and work log** (`bddf974`)
  - Main page shows each run's time, a plain-English summary of the results and three actions: open charts, what changed & impact (code/data/settings changes vs the previous run and how headline numbers moved), and one-click Restore with Undo and Push. Execution details move into each run's record (local + GitHub notes).
  - New local app (python -m cardiac_imaging.app): serves the history and a token-protected localhost API for restore/undo/push/download and chat; restore backs up the current code as a tag first and commits the run's snapshot.
  - Charts: full zoom viewer (wheel, pinch, drag, double-click, +/−/fit); state maps also saved as interactive HTML.
  - "Discuss a hypothesis" on every chart: chat with Claude that starts from the exact code that drew the chart (at the run's snapshot), its tables and the data model; uses Claude Code CLI, the Anthropic API, or a copyable prompt. Outcomes are recorded; scripts/consolidate_hypotheses.py writes docs/hypotheses/.
  - Data model in db/schema.py with meaning and usage of every column; rendered into db/README.md (ER diagram, which functions use each column) and checked against the real database by build_database.py and tests.
  - Every function now has a docstring (60 added); READMEs list all functions, including tests; pre-commit and CI enforce it.
  - Test suite: 100 synthetic-data tests (91% coverage) covering every layer, plus 6 real-data tests pinning the published IRRs, Table 1 shares, model sizes, change summary and row counts. Tests scrub git hook variables so they can never touch the real repo.
  - post-push workflow replaces readme-sync: docstring rule + tests (coverage ≥ 85%) + READMEs, and on main an English work-log entry in docs/WORK_LOG.md.
  - Fixes found by the tests: TIFF DPI settings now read at call time; restoring with only unsaved edits no longer errors; chart context falls back to current code when a snapshot lacks it.
- **Keep 'What changed' panels open when the page refreshes from GitHub** (`c783514`)
  - The results page re-renders after loading runs from GitHub; open panels used to snap shut. Open state is now remembered per run.
- **Fix chart-card button styling; add initial hypotheses log** (`4af5f8e`)
  - The image-button style also hit the new Zoom/Discuss buttons, turning them into full-width white bars; it is now scoped to the chart image only.
  - docs/hypotheses/ created by scripts/consolidate_hypotheses.py (no hypotheses recorded yet).

### Where the changes landed

| Area | Files | + lines | − lines |
|---|---|---|---|
| automation | 5 | 78 | 48 |
| code: analysis | 2 | 4 | 1 |
| code: app | 6 | 635 | 0 |
| code: core | 4 | 37 | 10 |
| code: db | 2 | 223 | 0 |
| code: figures | 6 | 70 | 18 |
| code: loaders | 4 | 12 | 0 |
| code: reporting | 6 | 521 | 141 |
| docs | 3 | 42 | 0 |
| other | 1 | 3 | 3 |
| repo root | 4 | 57 | 3 |
| scripts | 8 | 577 | 36 |
| tests | 14 | 1783 | 0 |

### Impact on the code

- New functions (215): `scripts/check_docs.py: main`, `scripts/check_docs.py: missing_docstrings`, `scripts/check_docs.py: source_files`, `scripts/consolidate_hypotheses.py: clean`, `scripts/consolidate_hypotheses.py: from_chart_discussions`, `scripts/consolidate_hypotheses.py: from_claude_code`, `scripts/consolidate_hypotheses.py: main`, `scripts/consolidate_hypotheses.py: merge`, `scripts/consolidate_hypotheses.py: render`, `scripts/consolidate_hypotheses.py: rid`, `scripts/consolidate_hypotheses.py: transcripts_dir`, `scripts/consolidate_hypotheses.py: user_texts`, `scripts/runs.py: refresh_all`, `scripts/update_readmes.py: column_usage`, `scripts/update_readmes.py: data_model_section`, `scripts/update_readmes.py: load_schema`, `scripts/work_log.py: area`, `scripts/work_log.py: bullets`, `scripts/work_log.py: entry`, `scripts/work_log.py: functions_at`, `scripts/work_log.py: git`, `scripts/work_log.py: main`, `scripts/work_log.py: prepend`, `scripts/work_log.py: resolve_range`, `scripts/work_log.py: test_counts` …

### Tests

✅ 100 passed, 0 failed, 0 skipped.
