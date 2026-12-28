# Study protocol summary

What this repo is building toward: a research paper on cardiac imaging use in Medicare fee-for-service, 2018–2024.
Definitions here describe what the code does today; `src/cardiac_imaging/config.py` remains the single source of truth.
Open decisions live in [PENDING.md](PENDING.md).

## At a glance
| | |
|---|---|
| Question | How did use of non-invasive ischaemic testing (stress echo, SPECT MPI, cardiac CTA, cardiac MRI including stress CMR, cardiac PET MPI) change in Medicare FFS from 2018 to 2024, nationally and by state, and is state CTA use associated with the density of physicians who bill for CTA? |
| Primary hypothesis | TODO (user): state it, with direction, before further analysis. |
| Primary outcome | TODO (user): e.g. change in CTA services per 1,000 FFS beneficiaries 2018→2024, or the adjusted density IRR. |
| Design | Serial cross-sectional (national and state trends) + state-level ecological regression (density models). |
| Population | Medicare FFS Part B services rendered in the 50 states + DC. Territories and invalid state codes excluded. |
| Years | 2018–2024 (`BASE_YEAR`–`END_YEAR`); density models use 2024 only. 2024 replaced 2023 as the end year on 2026-11-02 (user decision); 2023 results are kept in earlier runs. |
| Target journal | TODO (user). TIFF settings follow JACC artwork rules, so a JACC-family journal is assumed until confirmed. |
| Reporting checklist | RECORD (STROBE extension for routinely collected health data). |

## Data sources
| Table | Source | Used for |
|---|---|---|
| `partb_provider_service` | CMS Medicare Physician & Other Practitioners — by Provider and Service PUF, one file per year | Numerators (services), provider counts, specialty, RUCA, place of service |
| `state_ffs_enrollment` | CMS Program Statistics — Original Medicare enrollment by state (table AB 14 for 2018 and 2024, AB 2 for 2023; Part A and/or B, person-years). State values equal KFF's re-publication for 2018 and 2023 (NV, SC off by 1); KFF's 2024 vintage is 0.05–0.15% lower in every state, so AB 14 is used (user decision 2026-11-02) | State denominators |
| `MEDICARE_ENROLLMENT` (config) | CMS Program Statistics — national Original Medicare enrollment | National denominators |
| `gv_puf` | CMS Medicare Geographic Variation PUF, 2024 (file covers 2014–2024) | State mean beneficiary age and % female (model covariates) |

## Definitions (as coded)
| Modality | HCPCS | Group |
|---|---|---|
| Stress Echo | 93350, 93351 (stress echo; resting TTE 93306–93308 not counted since 2026-11-04) | Traditional |
| SPECT MPI | 78451, 78452 | Traditional |
| Cardiac CTA | 75574 (coronary CTA only) | Advanced |
| Cardiac MRI | 75557, 75561 (morphology + function) and stress CMR 75559, 75563; 75558/75560/75562/75564 listed but retired from CPT in 2010 (no rows). The flow-mapping add-on 75565 is not counted since 2026-11-04 (it was ~25–31% of the old CMR count, as a second line on the same study). Legend: "Cardiac MRI (stress CMR included)". | Advanced |
| Cardiac PET | 78491, 78492 (PET); 78430, 78431 (PET with concurrent CT, from 2020) | Advanced |
| Invasive coronary angiography (comparator, switched off) | 93454–93461 (diagnostic cath with coronary angiography) | — |
| TAVR (comparator, switched off) | 33361–33366 (all access routes; bypass add-ons 33367–33369 excluded) | — |
| Coronary artery calcium score, CACS (comparator, switched off) | 75571 | — |
| Cardiac structural CT (Figure 4 context only) | 75572 (cardiac CT with contrast, no coronary CTA — the code a TAVR-planning CT may be billed under instead of 75574; 75573 congenital not plotted, ≤500/yr). Added 2026-11-11 | — |
| Invasive FFR (Figure 5 context only) | 93571 (first vessel; add-on 93572 not counted). Added 2026-11-11 | — |
| Resting TTE (Figure 1 context column only) | 93303, 93304, 93306, 93307, 93308 (93305 listed in the definition, no rows); 93306 is ~95% of the volume. Added 2026-12-17 (user); never in market share, Table 1 or the totals | — |
| FFR-CT (Figure 5 context only) | 0501T + 0504T through 2023, Category I 75580 from 2024 (0502T/0503T technical components not counted). Added 2026-11-11 | — |

The comparators (ICA and TAVR added 2026-10-24, CACS 2026-11-02) were switched off by the user 2026-11-04
(`config.INCLUDE_COMPARATORS`, env `CARDIAC_COMPARATORS=1` restores them). When on they appear only in Figure 1 and in
the comparator maps (numbered after the modality maps) and are kept out of the modality definitions, so market share, Table 1, the Traditional/Advanced totals
and the state summary stay imaging-only. Codes stable 2018–2024; 98–99%
billed in facilities, so rows are the professional component. PCI codes (92920–92944) are not included.
**TAVR services = 2 × procedures**: both heart-team physicians bill the same TAVR code (modifier 62), so cardiology
bills ~49% of TAVR services and cardiac/thoracic/vascular surgery ~49% in every year (2024: 48,306 vs 47,862 of
97,814; ratio within 3% of 1 every year, table `tavr_cosurgeon_check`). The PUF cannot pair the two lines, so Figure 4
plots services ÷ 2 as TAVR procedures (`config.TAVR_SERVICES_PER_PROCEDURE`, user decision 2026-11-11). The comparator
map (comparator maps, switched off) still shows services. Wyoming has no TAVR rows in 2018–2019 (none or suppressed); its
2018 and change panels are grey.

Codes deliberately or possibly out of scope (must be stated in Methods): resting TTE 93303–93308 (dropped from the modalities 2026-11-04; a Figure 1 context column since 2026-12-17), TEE 93312,
CMR flow-mapping add-on 75565,
calcium score 75571 (comparator / Figure 4 only), structural cardiac CT 75572 (Figure 4 only) and 75573, FFR-CT 0501T–0504T and 75580
and invasive FFR 93571 (Figure 5 only); PET perfusion + metabolic 78432/78433,
metabolic/viability PET 78429/78459, and the absolute blood-flow add-on 78434 (an add-on to a perfusion study, so
never counted as a separate study). PET codes set by the user on 2026-10-24 (PENDING.md, Resolved).

- **Rate**: services (`Tot_Srvcs`) per 1,000 FFS beneficiaries. Nationally: national FFS enrollment; by state: state FFS
  enrollment.
- **Specialty groups**: Radiology = Diagnostic Radiology, Nuclear Medicine, Interventional Radiology. Cardiology =
  Cardiology, Interventional Cardiology, Clinical Cardiac Electrophysiology, Advanced Heart Failure and Transplant
  Cardiology. Everyone else = Other.
- **Rural/urban**: rendering provider's ZIP RUCA, ≤ 3 urban, > 3 rural; unknown RUCA dropped from segment analyses only.
  National totals (Figure 1, rates, change summary) keep every row, so they equal Table 1 (user decision 2026-12-27; before that the national trend was built from the segment aggregates and was ≤ 0.1% low).
- **Setting**: `Place_Of_Srvc` F (facility) / O (office).
- **State with no rows in a year**: left missing in `state_rate_change` (no delta, grey on the change map, out of that
  year's dispersion statistics and of the "rose in x of y states" counts), never filled with 0: an absent state means
  every provider row was suppressed or there was no program (user 2026-12-28; before that 2018 PET/CMR gaps counted as increases).

## Models (Figures S1–S4; moved to the supplement 2026-11-04; S2/S3 = radiologist/cardiologist density, S4 = forest since 2026-12-17)
- Unit: state (≤ 51). Outcome: END_YEAR (2024) CTA service count. Offset: log state FFS enrollment. Family: negative binomial
  (NB2), Poisson start values.
- Exposure: CTA-billing NPIs per 100,000 FFS beneficiaries — all providers (S1), radiology (S2), cardiology (S3); forest plot S4.
  Density is in natural units, so the IRR is per 1 additional CTA-billing NPI per 100,000 beneficiaries.
- Covariates: state mean beneficiary age and % female (z-scored). Unadjusted and adjusted IRRs both reported; VIFs
  checked (> 5 flags collinearity).
- Specialty models keep only states with ≥ 1 specialty CTA biller (logged in `filter_log`).
- **Sensitivity (post hoc, reviewer R2 circularity):** the same three models with the exposure replaced by all
  radiologists / cardiologists billing any Part B service in the end year per 100,000 FFS beneficiaries, so the exposure is not
  selected by billing CTA. Reported per +1 per 100,000 and per +1 SD (comparable across exposures). Table
  `density_sensitivity_workforce`. Caveat: measures the whole specialty, not trained CCTA readers.
  The end-year and 2018 cross-sections of this exposure (radiologists + cardiologists) vs the CTA rate are kept as the
  table `workforce_density_by_year` only (their figures, formerly S3/S4, were dropped by the user 2026-11-04). Two
  cross-sections, not a test of change within states.
  Figure S5: change-on-change by state, 2018→end year, shown as the partial-regression (added-variable) plot of the
  count model Δlog CTA ~ Δlog physicians + Δlog FFS (OLS, HC3 SEs); the Δ rate ~ Δ density slopes (with/without DC and MN)
  stay in the model table.
  Figure 3 (6 with the comparator maps on): states ranked by Δ CTA rate per 1,000, 2018→end year, with median, IQR and P90/P10 of state rates per year.
  Both axes share the FFS denominator, which fell ~11% (median state) as MA grew, so Δ density mostly reflects the
  shrinking denominator (median physician count +3.7%). The count model Δlog CTA ~ Δlog physicians + Δlog FFS removes
  that and is the one to interpret. Tables `workforce_cta_change_by_state`, `workforce_cta_change_models`.

## Outputs → manuscript
| Output | Content |
|---|---|
| Figure 1 | Volume vs FFS enrollment vs rate, 2018–2024: resting-TTE context column first (leftmost, user 2026-12-17), then the five modalities (comparator columns only when switched on). Tables `national_volume_rates`, `change_summary` |
| Figure 2 | State rate maps 2018 / 2024 / change, all five modalities as rows A–E in one figure (the five separate map figures 2–6 were merged by the user 2026-12-26 for the journal's 8-display-item limit; each row keeps its own scale) |
| Figure 3 | States ranked by change in CTA rate per 1,000, 2018→2024, with per-year dispersion statistics (post hoc). Numbered 6 when the comparator maps (3–5: ICA, TAVR, CACS) are switched on |
| Figure 4 | Cardiac CTA, TAVR procedures (services ÷ 2), standalone CACS and structural cardiac CT 75572: national rate per 1,000 FFS by year on one axis (loaded for this figure even with the comparators switched off). Table `tavr_cosurgeon_check` holds the cardiology/surgery split behind the ÷ 2 |
| Figure 5 | Invasive FFR (93571) and FFR-CT (0501T/0504T, 75580 from 2024): national rate per 1,000 FFS by year (context for the CTA trend; table `ffr_rates`; moved from S6 to the main text by the user 2026-11-18; numbered 8 when the comparator maps are on) |
| Figure 6 | Modality share by rural/urban × office/facility (last main-text figure since 2026-12-17; was Figure 2, then 10) |
| Table 1 | Specialty distribution (Cardiology / Radiology / Other) by modality |
| Figure S1 | All-provider density vs CTA rate, NB fits (main-text Figure 8 until 2026-11-04) |
| Figures S2–S3 | Radiologist and cardiologist density models (S3–S4 until 2026-12-17) |
| Figure S4 | Forest plot of density IRRs, unadjusted vs adjusted (main-text Figure 9 until 2026-11-04; S2 until 2026-12-17) |
| Figure S5 | Partial-regression plot of Δlog CTA on Δlog physicians, adjusted for Δlog FFS, 2018→2024 (post hoc) |

| Figure S6 | 2024 state rates, all modalities, one panel each, on one shared log10 green scale (unnumbered composite until 2026-12-17; per-panel purple scales until 2026-12-26) |

## Known limitations — check every claim against these
- **Small-cell suppression**: the PUF omits provider × HCPCS × place-of-service rows with < 11 beneficiaries. Counts are
  undercounts, most in low-volume (often rural, small) states, and NPIs with few CTAs are invisible to the density measure.
- **Geography mismatch**: services are assigned to the rendering provider's state, enrollment to the beneficiary's state
  of residence. Cross-border care (e.g. DC, states served by neighbouring academic centres) distorts state rates.
- **FFS only, shrinking denominator**: national FFS enrollment fell from 38.0 M (2018) to 33.2 M (2024) as Medicare
  Advantage grew, unevenly by state. A rate change mixes practice change with a changing FFS population.
- **Services, not patients**: facility rows carry only the professional (interpretation) component; `Tot_Srvcs` counts
  services, and `Tot_Benes` is not unique across providers. Never describe results as patients or studies performed.
- **2020 is a COVID discontinuity**: trend statements need a sensitivity analysis excluding 2020.
- **2024 data vintage**: the 2024 claims file is CMS release R26 (May 2026); 2018–2023 are the files downloaded in
  February 2026. CMS re-released 2013–2022 in November 2025 (R25); if the 2018 file predates that, small revisions are
  possible — check the 2018 row count against CMS before submission. From 2024 CMS excludes Part B
  immunosuppressive-drug-only (PBID) beneficiaries from its Part B counts; the Part A and/or B denominator used here is
  not affected.
- **CPT code changes inside the window**: every modality's code set must be audited year by year for added or deleted
  codes. PET: CPT 2020 split PET perfusion into PET only (78491/78492) and PET with concurrent CT (78430/78431); both
  are counted since 2026-10-24, so the series is continuous. This was a correction of a coding error found while
  reviewing the PET trend; report it in Methods as such. CMR was audited 2026-11-04 (per-code counts; 75565 add-on removed).
  Stress echo, SPECT and CTA still need the same audit.
- **Ecological design**: n ≤ 51; associations are state-level only (no individual-level inference). Density and use can
  drive each other (supply-induced demand vs demand attracting physicians), so no causal language. Neighbouring states
  are not independent (spatial autocorrelation). Keep covariates few for 51 units, and report how many density measures
  were tested.
- **Exposure–outcome coupling**: density counts NPIs that billed CTA, and the outcome counts the CTAs they billed, from
  the same rows. A state with more CTAs mechanically has more visible billers (worsened by suppression). An independent
  workforce measure is needed as a sensitivity analysis (see PENDING.md).

## Rules for producing the manuscript
- Every number in the text comes from a run's `tables/*.csv` and is cited with its run id. Never hand-compute,
  hand-type or hand-edit a reported number; regenerate it.
- `docs/ANALYSIS_PLAN.md` (to be written) holds primary/secondary outcomes and pre-specified sensitivity analyses. Any
  later change is dated, explained, and labelled post hoc. Exploratory results go to `docs/hypotheses/` as post hoc.
- Language: "associated with", "rate per 1,000 FFS beneficiaries", "services" (not patients or scans per person).
  Every IRR is reported with its unit, 95% CI and the adjustment set.
- Citations: every reference carries a DOI or PMID that was actually checked. Anything unverified is marked `[verify]`;
  never invent a citation, trial result or guideline class.
- Background to check and cite (verify before use): 2021 AHA/ACC multisociety chest pain guideline; 2019 ESC chronic
  coronary syndromes guideline; ISCHEMIA, SCOT-HEART and PROMISE trials; CMS payment changes for coronary CTA during the
  window as possible context for CTA growth.

## Working efficiently
- Before querying the database, look at `runs/latest/tables/` and `docs/hypotheses/` — the answer may already exist.
- Quick checks: read-only DuckDB queries from the scratchpad, never new code in `src/` for a one-off question.
- New open questions or decisions for the user go to `docs/PENDING.md`, not only into chat.
