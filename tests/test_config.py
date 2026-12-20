"""Invariants of the single source of truth (config.py) and the figure catalog."""
import importlib
import re

from cardiac_imaging import config
from cardiac_imaging.figures import catalog


def test_population_rules():
    """Territories and invalid codes are excluded; specialty groups don't overlap."""
    assert set(config.TERR) <= set(config.EXCLUDED_AREAS)
    assert {'XX', 'ZZ', ''} <= set(config.EXCLUDED_AREAS)
    assert not set(config.RAD_TYPES) & set(config.CARD_TYPES)
    assert "NOT IN" in config.EXCL_SQL and "Rndrng_Prvdr_State_Abrvtn" in config.EXCL_SQL


def test_geography_lookups_cover_50_states_plus_dc():
    """Name and FIPS lookups agree on the same 51 jurisdictions."""
    abbrs = set(config.STATE_ABBR_MAP.values())
    assert len(abbrs) == 51 and 'DC' in abbrs and not abbrs & set(config.TERR)
    assert set(config.FIPS2ABBR.values()) == abbrs
    assert all(len(k) == 2 and k.isdigit() for k in config.FIPS2ABBR)


def test_study_window_and_enrollment():
    """National enrollment exists for every study year."""
    assert config.BASE_YEAR < config.END_YEAR
    assert set(range(config.BASE_YEAR, config.END_YEAR + 1)) <= set(config.MEDICARE_ENROLLMENT)
    assert all(v > 1_000_000 for v in config.MEDICARE_ENROLLMENT.values())


def test_modality_sql_maps_every_cardiac_code():
    """Every code in the HCPCS filter is assigned a modality and a modality type."""
    codes = set(re.findall(r"'(\d{5})'", config.CARDIAC_HCPCS_WHERE))
    for code in codes:
        assert code in config.MODALITY_CASE and code in config.MODALITY_TYPE_CASE
    assert config.CTA_CODE in codes
    assert set(config.STRESS_ECHO_CODES) == {'93350', '93351'} and set(config.SPECT_CODES) == {'78451', '78452'}
    assert set(config.CMR_CODES) | set(config.STRESS_CMR_CODES) <= codes and '75565' not in codes and '93306' not in codes
    assert not set(config.ICA_CODES + config.TAVR_CODES + config.CACS_CODES) & codes


def test_context_series_codes_stay_out_of_the_imaging_totals():
    """Figures 8 and 9 context codes (TAVR, CACS, 75572, 93571, FFR-CT incl. 75580) never enter the modality filter."""
    codes = set(re.findall(r"'(\d{5})'", config.CARDIAC_HCPCS_WHERE))
    ctx = {c for codes_ in {**config.RATE_TREND_PROCS, **config.FFR_PROCS}.values() for c in codes_}
    assert not ctx & codes and '75574' not in ctx
    assert config.CARDIAC_CT_CODES == ('75572',) and config.FFR_CODES == ('93571',)
    assert set(config.FFRCT_CODES) == {'0501T', '0504T', '75580'} and '0502T' not in ctx and '93572' not in ctx
    assert config.SERVICES_PER_PROCEDURE == {config.TAVR_LABEL: 2}


def test_pet_codes_are_perfusion_pet_with_and_without_ct():
    """Cardiac PET = 78491, 78492, 78430, 78431 (Advanced); add-on 78434 and metabolic/combined codes are not counted."""
    import duckdb
    codes = ['78491', '78492', '78430', '78431', '78432', '78433', '78429', '78459', '78434']
    rows = duckdb.sql(f"""SELECT HCPCS_Cd, {config.MODALITY_CASE} AS modality, {config.MODALITY_TYPE_CASE} AS grp,
                                 {config.CARDIAC_HCPCS_WHERE} AS kept
                          FROM (SELECT unnest({codes}) AS HCPCS_Cd)""").fetchall()
    got = {c: (m, g, k) for c, m, g, k in rows}
    for c in ('78491', '78492', '78430', '78431'):
        assert got[c] == ('Cardiac PET', 'Advanced', True)
    for c in ('78432', '78433', '78429', '78459', '78434'):
        assert got[c] == (None, None, False)


def test_relative_env_paths_resolve_inside_repo(monkeypatch):
    """CARDIAC_* relative paths are resolved against the repo root."""
    monkeypatch.setenv('CARDIAC_OUTPUT_DIR', 'some/out')
    fresh = importlib.reload(config)
    try:
        assert fresh.OUTPUT_DIR == fresh.REPO_ROOT / 'some' / 'out'
    finally:
        monkeypatch.delenv('CARDIAC_OUTPUT_DIR')
        importlib.reload(config)


def test_catalog_entries_are_complete_and_unique():
    """Every figure has a unique stem, a known section, and code + table references."""
    stems = [f['stem'] for f in catalog.FIGURES]
    # Figures 1–10 + S1–S6 = 16, the merged Figures 2–6 candidate, plus the three comparator maps when the comparators are on
    assert len(stems) == len(set(stems)) == 17 + len(config.COMPARATORS)
    for f in catalog.FIGURES:
        assert f['section'] in catalog.SECTIONS
        assert f['title'] and f['caption'] and f['label']
        assert f['sources'] and f['tables']


def test_catalog_sources_point_at_real_functions():
    """Each 'module:function' in the catalog exists (so chart discussions load real code)."""
    for f in catalog.FIGURES:
        for ref in f['sources']:
            module, func = ref.split(':')
            mod = importlib.import_module(f'cardiac_imaging.{module}')
            assert callable(getattr(mod, func, None)), ref


def test_load_dotenv_fills_unset_vars_only(tmp_path, monkeypatch):
    """.env values (quoted or not, with comments) fill unset variables but never override ones already set."""
    env = tmp_path / '.env'
    env.write_text('# comment\nCMS_X_ONE="/a b/c"\nCMS_X_TWO=plain  # trailing note\nCMS_X_SET=from_file\nCMS_X_EMPTY=\nnot a line\n')
    monkeypatch.delenv('CMS_X_ONE', raising=False)
    monkeypatch.delenv('CMS_X_TWO', raising=False)
    monkeypatch.setenv('CMS_X_SET', 'from_shell')
    config.load_dotenv(env)
    import os
    assert os.environ['CMS_X_ONE'] == '/a b/c' and os.environ['CMS_X_TWO'] == 'plain'
    assert os.environ['CMS_X_SET'] == 'from_shell' and 'CMS_X_EMPTY' not in os.environ
    for k in ('CMS_X_ONE', 'CMS_X_TWO'):
        monkeypatch.delenv(k)
    config.load_dotenv(tmp_path / 'missing.env')     # no file → no error


def test_setup_script_is_valid_bash_and_documents_steps():
    """scripts/setup_laptop.sh parses, never deletes anything, and covers every setup step."""
    import subprocess
    from conftest import REAL_REPO
    script = REAL_REPO / 'scripts' / 'setup_laptop.sh'
    assert subprocess.run(['bash', '-n', str(script)]).returncode == 0
    text = script.read_text()
    assert ' rm ' not in text and 'rm -' not in text
    for needle in ('pip install -q -e ".[notebook,test]"', 'install_hooks.sh', 'build_database.py', '-m real_data',
                   'runs.py fetch --all', 'auth login', '> .env.setup', 'cardiac_imaging.app'):
        assert needle in text, needle


def test_resting_tte_is_a_figure1_context_column_only():
    """Resting TTE (93303–93308) is the leftmost Figure 1 column, ahead of the five modalities, and shares no code with them."""
    from cardiac_imaging.style import FIG1_ORDER, PROC_ORDER
    assert FIG1_ORDER == [config.TTE_LABEL] + PROC_ORDER + list(config.COMPARATORS)
    assert set(config.TTE_CODES) == {'93303', '93304', '93305', '93306', '93307', '93308'}
    modality_codes = (set(config.STRESS_ECHO_CODES) | set(config.SPECT_CODES) | set(config.CMR_CODES)
                      | set(config.STRESS_CMR_CODES) | set(config.PET_CODES) | {config.CTA_CODE})
    assert not set(config.TTE_CODES) & modality_codes
    assert not any(c in config.CARDIAC_HCPCS_WHERE for c in config.TTE_CODES)   # never loaded as a modality
