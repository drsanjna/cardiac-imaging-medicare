"""Regression tests on the real CMS data (skipped when ~/Downloads/cms_parquet/cms.duckdb is absent, e.g. in CI).

These pin the published numbers: if a code change moves them, the change is a bug unless deliberately approved.
Run before pushing analysis changes:  pytest -m real_data
"""
import json

import duckdb
import pytest

from cardiac_imaging import config, pipeline
from cardiac_imaging.db import schema
from conftest import REAL_DB

pytestmark = [pytest.mark.real_data,
              pytest.mark.skipif(not REAL_DB.exists(), reason='real cms.duckdb not available')]

# End year 2024 since 2026-11-02 (user decision; 2023 values: 1.1878 / 1.2307 / 1.1572).
GOLDEN_IRR = {'All CTA-billing providers': (1.1575, 1.1099, 1.2071),
              'Radiologists': (1.2301, 1.1486, 1.3174),
              'Cardiologists': (1.0798, 1.0117, 1.1524)}
# Sensitivity (R2 circularity): adjusted IRR per +1 radiologist/cardiologist (any Part B) per 100,000 FFS, 2024.
GOLDEN_WORKFORCE_IRR = {'All CTA-billing providers': 1.0032, 'Radiologists': 1.0043, 'Cardiologists': 1.0089}
GOLDEN_ROWS = {2018: 9_961_865, 2019: 10_140_228, 2020: 9_449_361, 2021: 9_886_177, 2022: 9_755_427, 2023: 9_660_647,
               2024: 9_781_673}


def test_real_database_matches_data_model():
    """The live database still matches db/schema.py."""
    con = duckdb.connect(str(REAL_DB), read_only=True)
    assert schema.validate(con) == []
    rows = dict(con.execute("SELECT year, COUNT(*) FROM partb_provider_service GROUP BY year").fetchall())
    assert rows == GOLDEN_ROWS


@pytest.fixture(scope='module')
def real_run(tmp_path_factory):
    """One full run on the real data (no TIFFs, not published, isolated folders)."""
    import plotly.graph_objects as go
    from PIL import Image
    from cardiac_imaging import config
    from conftest import make_repo
    base = tmp_path_factory.mktemp('real')
    mp = pytest.MonkeyPatch()
    for k, v in dict(REPO_ROOT=make_repo(base / 'repo'), RUNS_DIR=base / 'runs', OUTPUT_DIR=base / 'out',
                     LOG_DIR=base / 'logs', PUBLISH_RUNS=False, SAVE_TIFF=False).items():
        mp.setattr(config, k, v)
    mp.setattr(go.Figure, 'write_image', lambda self, p, **kw: Image.new('RGB', (10, 10)).save(p))
    ctx = pipeline.run_all(database=str(REAL_DB), report_errors=False)
    mp.undo()
    return ctx


def test_headline_irrs_unchanged(real_run):
    """Adjusted density IRRs and CIs match the published values to 4 decimals."""
    for model, (irr, lo, hi) in GOLDEN_IRR.items():
        h = real_run['headline'][f'Adjusted IRR — {model}']
        assert (round(h['irr'], 4), round(h['lo'], 4), round(h['hi'], 4)) == (irr, lo, hi), model


def test_table1_cta_shares_unchanged(real_run):
    """Radiologists read 58.3% and cardiologists 37.6% of cardiac CTAs in 2024."""
    t1 = real_run['tables']['table1_specialty_distribution']
    assert round(t1.loc['Cardiac CTA', 'Radiology %'], 1) == 58.3
    assert round(t1.loc['Cardiac CTA', 'Cardiology %'], 1) == 37.6


def test_physician_counts_and_states(real_run):
    """Model sizes: 51 / 49 / 50 states; 3,223 / 1,746 / 1,353 unique physicians (2024)."""
    nb = real_run['tables']['nb_density_models']
    assert list(nb['states']) == [51, 49, 50] and list(nb['physicians']) == [3223, 1746, 1353]


def test_change_summary_unchanged(real_run):
    """2018→2024 rate change per modality under the ischaemic-testing scope set 2026-11-04 (stress echo instead of resting
    TTE; CMR without the 75565 add-on; comparators off). Before that change: Echo (TTE) +6.8, SPECT −25.6, CTA +277.9,
    MRI +173.6, PET +81.8, ICA −15.3, TAVR +72.3, CACS +554.1."""
    cs = real_run['tables']['change_summary']['rate_pct'].round(1).to_dict()
    expected = {'Stress Echo': -28.8, 'SPECT MPI': -25.6, 'Cardiac CTA': 277.5, 'Cardiac MRI': 150.9, 'Cardiac PET': 81.8,
                config.TTE_LABEL: 6.8}   # resting TTE 93303–93308, Figure 1 context column added 2026-12-17 (7.76 M → 7.25 M services)
    if config.COMPARATORS:
        expected.update({'Invasive Coronary Angiography': -15.3, 'TAVR': 72.3, 'CACS': 554.1})
    assert cs == expected


def test_manifest_records_real_rows(real_run):
    """The run records all 68,635,378 claim rows (2018–2024)."""
    m = json.loads((real_run['run_dir'] / 'manifest.json').read_text())
    assert m['data']['claims_rows_total'] == sum(GOLDEN_ROWS.values())


def test_workforce_sensitivity_irrs(real_run):
    """Whole-workforce exposure (not selected by CTA billing) still gives adjusted IRRs above 1 for all three models."""
    t = real_run['tables']['density_sensitivity_workforce'].xs('Whole specialty workforce (sensitivity)', level='exposure')
    for model, irr in GOLDEN_WORKFORCE_IRR.items():
        assert round(t.loc[model, 'IRR adj per +1 per 100k'], 4) == irr and t.loc[model, 'CI low'] > 1


def test_workforce_density_by_year(real_run):
    """Figures S3/S4: whole-workforce density vs CTA rate is positive in 2024 (IRR 1.0032) and in 2018 (1.0041)."""
    t = real_run['tables']['workforce_density_by_year']
    assert round(t.loc[2024, 'IRR adj per +1 per 100k'], 4) == 1.0032 and t.loc[2024, 'physicians'] == 62103
    assert round(t.loc[2018, 'IRR adj per +1 per 100k'], 4) == 1.0041 and t.loc[2018, 'physicians'] == 57343


def test_workforce_change_models(real_run):
    """Figure S5: Δ rate ~ Δ density slope 0.026 (shared FFS denominator); count model elasticity 0.27, not significant."""
    t = real_run['tables']['workforce_cta_change_models']
    assert round(t.loc['Δ rate ~ Δ density (all states)', 'estimate'], 4) == 0.0265
    c = t.loc['Δlog CTA ~ Δlog physicians + Δlog FFS']
    assert round(c['estimate'], 2) == 0.27 and c['CI low'] < 0 < c['CI high']


def test_tavr_procedures_and_context_series(real_run):
    """Figures 8 and 9 context series on the real data (added 2026-11-11): TAVR procedures = services ÷ 2, with cardiology
    and surgery each billing ~49% of services; 75572, 93571 and FFR-CT (0501T+0504T, then 75580) volumes."""
    import pandas as pd
    d = real_run['run_dir'] / 'tables'
    check = pd.read_csv(d / 'tavr_cosurgeon_check.csv').set_index('year')
    assert check.loc[2018, 'total_services'] == 64_891 and check.loc[2024, 'total_services'] == 97_814
    assert check.loc[2024, 'cardiology'] == 48_306 and check.loc[2024, 'surgery'] == 47_862
    assert ((check['cardiology_to_surgery_ratio'] - 1).abs() < 0.03).all()
    fig8 = pd.read_csv(d / 'cta_tavr_cacs_rates.csv').set_index(['procedure_category', 'year'])
    assert fig8.loc[(config.TAVR_LABEL, 2024), 'total_services'] == 48_907 and fig8.loc[(config.TAVR_LABEL, 2024), 'unit'] == 'procedures'
    assert fig8.loc[(config.TAVR_LABEL, 2024), 'rate_per_1000'] == pytest.approx(1.472, abs=0.001)
    assert fig8.loc[(config.CARDIAC_CT_LABEL, 2018), 'total_services'] == 18_430
    assert fig8.loc[(config.CARDIAC_CT_LABEL, 2024), 'total_services'] == 57_691
    assert fig8.loc[('Cardiac CTA', 2024), 'total_services'] == 196_120   # Figure 1 trend keeps unknown-RUCA rows since 2026-12-27 (was 195,944)
    assert fig8.loc[(config.CACS_LABEL, 2024), 'total_services'] == 102_866
    ffr = pd.read_csv(d / 'ffr_rates.csv').set_index(['procedure_category', 'year'])
    assert ffr.loc[(config.FFR_LABEL, 2018), 'total_services'] == 45_894 and ffr.loc[(config.FFR_LABEL, 2024), 'total_services'] == 36_989
    assert ffr.loc[(config.FFRCT_LABEL, 2018), 'total_services'] == 290       # 0504T only
    assert ffr.loc[(config.FFRCT_LABEL, 2023), 'total_services'] == 10_954    # 0501T 2,927 + 0504T 8,027
    assert ffr.loc[(config.FFRCT_LABEL, 2024), 'total_services'] == 22_974    # 75580 only


def test_state_change_counts_treat_missing_years_as_unmeasurable(real_run):
    """CMR rose in 46 of 48 measurable states and PET in 33 of 39; states without rows in a year carry NaN, not 0 (manuscript 2026-12-28)."""
    src = real_run['tables']['state_rate_change'].reset_index()
    all_states = set(src['state'])                      # the 50 states + DC (every one bills CTA in both years)
    assert len(all_states) == 51
    expected = {'Cardiac MRI': (48, 46, {'ND', 'NV', 'WY'}),
                'Cardiac PET': (39, 33, {'HI', 'MT', 'AR', 'DC', 'ID', 'NH', 'NM', 'OR', 'SC', 'RI', 'WV', 'WY'}),
                'Stress Echo': (51, 1, set()), 'SPECT MPI': (51, 0, set()), 'Cardiac CTA': (51, 50, set())}   # CTA fell only in WY
    for proc, (measurable, increased, unmeasurable) in expected.items():
        sub = src[src['procedure_category'] == proc]
        measured = sub.loc[sub['rate_delta'].notna(), 'state']
        assert all_states - set(measured) == unmeasurable, proc          # NaN delta, or no rows in either year (HI, MT for PET)
        assert (len(measured), (sub['rate_delta'] > 0).sum()) == (measurable, increased), proc
