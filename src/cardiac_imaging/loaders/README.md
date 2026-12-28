# `src/cardiac_imaging/loaders/`

> Loaders: pull analysis-ready DataFrames out of the database (claims, enrollment, demographics, providers).

[← Project README](../../../README.md)

## How it connects

Solid `A --> B` = B imports A (A feeds B). Dotted = A runs B. Other directories are collapsed to one box.

```mermaid
flowchart LR
  subgraph here["src/cardiac_imaging/loaders/"]
    n_claims_py["claims.py"]
    n_demographics_py["demographics.py"]
    n_enrollment_py["enrollment.py"]
    n_providers_py["providers.py"]
  end
  n_audit_py["audit.py"]
  n_config_py["config.py"]
  n_db_["db/"]
  n_pipeline_py["pipeline.py"]
  n_audit_py --> n_claims_py
  n_audit_py --> n_demographics_py
  n_audit_py --> n_providers_py
  n_claims_py --> n_pipeline_py
  n_config_py --> n_claims_py
  n_config_py --> n_demographics_py
  n_config_py --> n_enrollment_py
  n_config_py --> n_providers_py
  n_demographics_py --> n_pipeline_py
  n_enrollment_py --> n_db_
  n_enrollment_py --> n_pipeline_py
  n_providers_py --> n_pipeline_py
```

## Files

| File | What it does |
|---|---|
| [`claims.py`](claims.py) | Claims-level cardiac imaging data: specialty guard, procedure-level detail, segment aggregates. |
| [`demographics.py`](demographics.py) | State mean age and % female from the CMS Geographic Variation PUF (model covariates). |
| [`enrollment.py`](enrollment.py) | State-level Original Medicare (FFS) enrollment: parse CMS workbooks at upload, read back as {state: ffs}. |
| [`providers.py`](providers.py) | Physician density by state (all / radiology / cardiology), END_YEAR: CTA billers (main models) and the whole |

## Functions

Every function and class in this directory, including internal helpers.

**`claims.py`**
- `verify_specialty_strings(con)` — Every specialty string must exist verbatim in the PUF.
- `load_detail(con)` — One row per provider × HCPCS × year for the 5 cardiac modalities (territories excluded).
- `load_comparator_detail(con, label, codes)` — Rows for one comparator procedure (e.g. ICA, TAVR), labelled `label` (territories excluded, logged).
- `load_comparators(con, comparators)` — All comparator procedures (default config.COMPARATORS), one frame; an empty frame when they are switched off.
- `comparator_trend(df_comp)` — Total comparator services by year × procedure, in the national_trend format (empty in, empty out).
- `tavr_cosurgeon_split(con)` — TAVR services by year billed by cardiology, by cardiac/thoracic/vascular surgery and by everyone else, with the
- `aggregate_segments(df_detail)` — Services and unique NPIs by year × modality × rural/urban × place of service (Unknown RUCA dropped).
- `national_trend(df_detail)` — Total services by year × modality over every cardiac row, unknown RUCA included (only segment analyses drop it; user 2026-12-27).

**`demographics.py`**
- `_num(s)` *(internal)* — Parse CMS numeric text ('12.3%', '1,234', '*') to floats; suppressed values become NaN.
- `load_gv_demographics(con, year)` — DataFrame(state, mean_age, pct_female) for 50 states + DC in `year`.

**`enrollment.py`**
- `_finish(df, ffs_col, year)` *(internal)* — Drop note/total rows, map state names to codes, drop territories, return (year, state, ffs).
- `find_ffs_column(raw)` — Index of the FFS column: the first cell in the top rows (column 1 onward) whose text is one of FFS_HEADERS.
- `parse_enrollment(raw, year)` — Raw CMS enrollment sheet (read with header=None) → DataFrame(year, state, ffs).
- `enrollment_sheet(path)` — Sheet to read in an enrollment workbook: the AB 14 sheet if there is one, else AB 2, else the first sheet.
- `load_state_ffs(con, year)` — {state: FFS enrollment} for one year, from ENROLLMENT_TABLE.

**`providers.py`**
- `_specialty_npis(con, types, count_col)` *(internal)* — Unique CTA-billing NPIs per state for one specialty group, END_YEAR.
- `_with_enrollment(df, state_ffs, label)` *(internal)* — Attach FFS enrollment to a state frame and log states dropped for lacking it.
- `_specialty_frame(vol, npis, count_col, density_col, state_ffs, demo, label)` *(internal)* — State CTA volume + specialty NPI density + demographics; keeps states with ≥1 specialty biller.
- `load_cta_density_frames(con, state_ffs, demo)` — State-level CTA volume + NPI density + demographics, keyed 'all', 'rad', 'card'.
- `_workforce_where(year)` *(internal)* — Claim rows of `year` from US providers in the 50 states + DC.
- `load_workforce_density_frames(con, state_ffs, demo, year)` — Sensitivity analysis: state CTA volume vs density of ALL radiologists/cardiologists billing any Part B service.
- `national_workforce_counts(con, year)` — Unique radiologists / cardiologists / both billing any Part B service nationally in `year` (each NPI once).
- `national_physician_counts(con)` — COUNT(DISTINCT NPI) across all states combined — multi-state billers counted once.
- `report_states_without_billers(state_ffs, frames)` — Print which of the 50 states + DC had zero CTA billers of each specialty.

## Notes

<!-- BEGIN MANUAL -->
<!-- END MANUAL -->

<!-- Generated by scripts/update_readmes.py — edit docstrings, not this file. -->
