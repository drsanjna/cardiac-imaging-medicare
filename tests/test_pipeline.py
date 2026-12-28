"""End-to-end: a full recorded run on synthetic data, plus failure handling."""
import json

import pytest

import synthetic
from cardiac_imaging import config, pipeline, style
from cardiac_imaging.style import PROC_ORDER
from cardiac_imaging.figures.catalog import FIGURES


def test_run_completes_every_step(pipeline_run):
    """All steps succeed and the manifest says so."""
    m = json.loads((pipeline_run['run_dir'] / 'manifest.json').read_text())
    assert m['status'] == 'ok'
    assert [s['step'] for s in m['steps']] == [name for name, _ in pipeline.STEPS]
    assert all(s['status'] == 'ok' for s in m['steps'])


def test_run_produces_every_catalogued_figure(pipeline_run):
    """Each catalog entry has a PNG and a thumbnail; nothing uncatalogued is produced."""
    figs = pipeline_run['run_dir'] / 'figures'
    produced = {p.stem for p in figs.glob('*.png')}
    assert produced == {f['stem'] for f in FIGURES}
    assert {p.stem for p in (figs / 'thumbs').glob('*.png')} == produced
    assert (figs / 'interactive' / 'figure2_state_rate_maps.html').exists()


def test_run_saves_tables_and_records(pipeline_run):
    """Result tables, console log, filter log, headline IRRs, findings and an English summary are saved."""
    d = pipeline_run['run_dir']
    m = json.loads((d / 'manifest.json').read_text())
    for t in ('change_summary', 'national_market_share', 'nb_density_models', 'table1_specialty_distribution',
              f'state_summary_{config.END_YEAR}', 'filter_log', 'density_sensitivity_workforce', 'workforce_density_by_year',
              'workforce_cta_change_by_state', 'workforce_cta_change_models', 'state_rate_dispersion', 'cta_tavr_cacs_rates',
              'ffr_rates', 'tavr_cosurgeon_check'):
        assert (d / 'tables' / f'{t}.csv').exists(), t
    import pandas as pd
    fig8 = pd.read_csv(d / 'tables' / 'cta_tavr_cacs_rates.csv')
    assert set(fig8['procedure_category']) == {'Cardiac CTA', config.TAVR_LABEL, config.CACS_LABEL, config.CARDIAC_CT_LABEL}
    assert set(fig8.loc[fig8['procedure_category'] == config.TAVR_LABEL, 'unit']) == {'procedures'}
    assert set(fig8.loc[fig8['procedure_category'] != config.TAVR_LABEL, 'unit']) == {'services'}
    check = pd.read_csv(d / 'tables' / 'tavr_cosurgeon_check.csv').set_index('year')
    tavr = fig8[fig8['procedure_category'] == config.TAVR_LABEL].set_index('year')
    assert (tavr['total_services'] == check.loc[tavr.index, 'procedures_est']).all()     # Figure 8 TAVR = services ÷ 2
    ffr = pd.read_csv(d / 'tables' / 'ffr_rates.csv')
    assert set(ffr['procedure_category']) == {config.FFR_LABEL, config.FFRCT_LABEL} and (ffr['rate_per_1000'] > 0).all()
    comp_rows = {'Invasive Coronary Angiography', 'TAVR', 'CACS'} & set(pd.read_csv(d / 'tables' / 'change_summary.csv')['modality'])
    if config.COMPARATORS:
        cacs = pd.read_csv(d / 'tables' / 'cacs_state_rates.csv', index_col='state')
        assert pd.isna(cacs.loc['ME', 'rate_delta']) and pd.isna(cacs.loc['ME', f'rate_per_1000_{config.END_YEAR}'])   # no end-year rows
        assert comp_rows == {'Invasive Coronary Angiography', 'TAVR', 'CACS'}
        tavr = pd.read_csv(d / 'tables' / 'tavr_state_rates.csv', index_col='state')
    else:
        assert not comp_rows and not (d / 'tables' / 'cacs_state_rates.csv').exists()
        tavr = None
    sens = pd.read_csv(d / 'tables' / 'density_sensitivity_workforce.csv')
    assert list(pd.read_csv(d / 'tables' / 'workforce_density_by_year.csv')['year']) == [config.END_YEAR, config.BASE_YEAR]
    assert len(sens) == 6 and set(sens['exposure']) == {'CTA billers (original)', 'Whole specialty workforce (sensitivity)'}
    if tavr is not None:
        assert pd.isna(tavr.loc['VT', 'rate_delta']) and tavr.loc['VT', f'rate_per_1000_{config.END_YEAR}'] > 0   # no 2018 rows: no delta
    assert 'Invasive Coronary Angiography' not in pd.read_csv(d / 'tables' / 'national_market_share.csv').columns
    # A modality state with no rows in a year is missing in state_rate_change (never 0) and left out of that year's dispersion.
    src = pd.read_csv(d / 'tables' / 'state_rate_change.csv')
    nh = src[(src['state'] == 'NH') & (src['procedure_category'] == 'Cardiac PET')].iloc[0]
    assert pd.isna(nh['rate_delta']) and pd.isna(nh[f'rate_per_1000_{config.BASE_YEAR}']) and nh[f'rate_per_1000_{config.END_YEAR}'] > 0
    disp = pd.read_csv(d / 'tables' / 'state_rate_dispersion.csv').set_index(['procedure_category', 'year'])
    assert disp.loc[('Cardiac PET', config.BASE_YEAR), 'states'] == disp.loc[('Cardiac PET', config.END_YEAR), 'states'] - 1
    # Resting TTE is a Figure 1 context column: first in the Figure 1 tables, then the five modalities, nowhere else.
    cs = pd.read_csv(d / 'tables' / 'change_summary.csv')
    assert list(cs['modality'])[:6] == [config.TTE_LABEL] + PROC_ORDER
    nvr = pd.read_csv(d / 'tables' / 'national_volume_rates.csv')
    assert (nvr['procedure_category'] == config.TTE_LABEL).sum() == len(synthetic.YEARS)
    assert config.TTE_LABEL not in pd.read_csv(d / 'tables' / 'national_market_share.csv').columns
    assert config.TTE_LABEL not in set(pd.read_csv(d / 'tables' / 'table1_specialty_distribution.csv').iloc[:, 0])
    assert 'Adjusted IRR — All CTA-billing providers' in m['headline']
    assert m['findings']['irr_adjusted'] and m['summary'].startswith(f'From {config.BASE_YEAR} to {config.END_YEAR}')
    assert m['comparison']['previous'] is None
    assert m['data']['claims_rows_total'] > 0 and m['versions']['python']
    log = (d / 'console.log').read_text()
    assert 'ALL FIGURES COMPLETE' in log and '[filter]' in log


def test_run_snapshot_tag_and_reports(pipeline_run):
    """The code snapshot is tagged; gallery, PDF and index are built; `latest` points at the run."""
    from conftest import git
    d, repo = pipeline_run['run_dir'], pipeline_run['repo']
    m = json.loads((d / 'manifest.json').read_text())
    assert git(repo, 'rev-parse', f"{m['code']['tag']}^{{commit}}") == m['code']['snapshot']
    assert m['code']['exact'] is True
    assert (d / 'gallery.html').exists() and (d / 'all_figures.pdf').stat().st_size > 10_000
    assert (pipeline_run['runs_dir'] / 'index.html').exists()
    assert (pipeline_run['runs_dir'] / 'latest').resolve() == d.resolve()


def test_failure_is_recorded(synthetic_db, tmp_path, monkeypatch):
    """A failing step marks the run failed, names the step, writes logs/last_error.md, and re-raises."""
    def boom(ctx):
        """Simulated failure."""
        raise ValueError('synthetic failure')
    steps = list(pipeline.STEPS)
    steps[2] = ('figure1_decomposition', boom)
    monkeypatch.setattr(pipeline, 'STEPS', steps)
    with pytest.raises(ValueError, match='synthetic failure'):
        pipeline.run_all(database=str(synthetic_db))
    run = sorted(config.RUNS_DIR.glob('2*'))[-1]
    m = json.loads((run / 'manifest.json').read_text())
    assert m['status'] == 'failed' and m['error']['step'] == 'figure1_decomposition'
    assert 'stopped at' in m['summary']
    assert 'synthetic failure' in (config.LOG_DIR / 'last_error.md').read_text()


def test_no_record_mode(synthetic_db, stub_plotly):
    """record=False writes figures to OUTPUT_DIR and creates no run folder."""
    pipeline.run_all(database=str(synthetic_db), record=False)
    assert (config.OUTPUT_DIR / 'figure1_decomposition.png').exists()
    assert not config.RUNS_DIR.exists() or not list(config.RUNS_DIR.glob('2*'))


def test_tiffs_when_enabled(synthetic_db, stub_plotly, monkeypatch):
    """With SAVE_TIFF on, matplotlib and plotly figures get TIFF copies in figures/tiff/."""
    monkeypatch.setattr(config, 'SAVE_TIFF', True)
    monkeypatch.setattr(config, 'TIFF_LINEART_DPI', 100)
    monkeypatch.setattr(config, 'TIFF_PANEL_DPI', 100)
    pipeline.run_all(database=str(synthetic_db), record=False)
    tiffs = {p.stem for p in (config.OUTPUT_DIR / 'tiff').glob('*.tiff')}
    assert {'figure1_decomposition', 'figureS4_density_irr_forest', 'figure2_state_rate_maps',
            f'figure{style.RATE_TRENDS_FIG_NUM}_cta_tavr_cacs_rates', f'figure{style.FFR_FIG_NUM}_ffr_ffrct_rates',
            f'figure{style.MARKET_SHARE_FIG_NUM}_market_share'} <= tiffs
