"""Loaders: claims detail and filters, enrollment parsing, GV demographics, provider density."""
import numpy as np
import pandas as pd
import pytest

import synthetic
from cardiac_imaging.style import PROC_ORDER
from cardiac_imaging import audit, config
from cardiac_imaging.loaders import claims, demographics, enrollment, providers


def test_specialty_guard(con):
    """Passes when every specialty string exists; fails loudly when one is missing."""
    claims.verify_specialty_strings(con)
    import duckdb
    c = duckdb.connect()
    c.execute(f"CREATE TABLE {config.CLAIMS_TABLE} AS SELECT 'Cardiology' AS Rndrng_Prvdr_Type")
    with pytest.raises(AssertionError, match='Specialty string not found'):
        claims.verify_specialty_strings(c)


def test_load_detail_filters_and_classifies(con):
    """Only cardiac codes, no territories/invalid states, RUCA cast to Urban/Rural/Unknown, every row has a modality."""
    audit.FILTER_LOG.clear()
    df = claims.load_detail(con)
    assert set(df['procedure_category']) == set(PROC_ORDER)      # comparators (ICA, TAVR, CACS) never load here
    assert not set(df['HCPCS_Cd']) & (set(config.ICA_CODES) | set(config.TAVR_CODES) | set(config.CACS_CODES))
    assert not set(df['HCPCS_Cd']) & {'93306', '93307', '93308', '75565'}   # resting TTE and the CMR flow add-on are out
    assert 'PR' not in set(df['state']) and 'AA' in set(df['state'])
    assert set(df['rural_urban']) == {'Urban', 'Rural', 'Unknown'}
    assert set(df['modality_type']) == {'Advanced', 'Traditional'}
    assert '99213' not in set(df['HCPCS_Cd'])
    labels = [f['filter'] for f in audit.FILTER_LOG]
    assert any('excluding territories' in l for l in labels)


def test_load_comparators_off_by_default(con):
    """With comparators switched off, the loader and the trend return empty frames with the usual columns."""
    if config.COMPARATORS:
        pytest.skip('comparators switched on')
    df = claims.load_comparators(con)
    assert df.empty and list(df.columns) == claims.COMPARATOR_COLUMNS
    trend = claims.comparator_trend(df)
    assert trend.empty and list(trend.columns) == ['year', 'procedure_category', 'total_services']


def test_load_comparators_and_trend(con):
    """ICA, TAVR and CACS rows: only their codes, territories excluded and logged; trend has one row per year × procedure."""
    audit.FILTER_LOG.clear()
    df = claims.load_comparators(con, config.ALL_COMPARATORS)
    assert set(df['procedure_category']) == set(config.ALL_COMPARATORS) and 'PR' not in set(df['state'])
    for label, codes in config.ALL_COMPARATORS.items():
        assert set(df.loc[df['procedure_category'] == label, 'HCPCS_Cd']) <= set(codes)
        assert any(f['filter'] == f'{label} rows, excluding territories/invalid states' and f['dropped'] > 0
                   for f in audit.FILTER_LOG)
    trend = claims.comparator_trend(df)
    assert list(trend.columns) == ['year', 'procedure_category', 'total_services'] and len(trend) == len(synthetic.YEARS) * len(config.ALL_COMPARATORS)
    assert trend['total_services'].sum() == df['Tot_Srvcs'].sum()


def test_context_series_load_and_ffrct_code_switch(con):
    """Figure 8 / 9 context series load by their own codes; FFR-CT picks up 0504T before and 75580 in the end year."""
    df = claims.load_comparators(con, {**config.RATE_TREND_PROCS, **config.FFR_PROCS})
    assert set(df['procedure_category']) == set(config.RATE_TREND_PROCS) | set(config.FFR_PROCS)
    ffrct = df[df['procedure_category'] == config.FFRCT_LABEL]
    assert set(ffrct.loc[ffrct['year'] == synthetic.END, 'HCPCS_Cd']) == {synthetic.FFRCT_END_CODE}
    assert set(ffrct.loc[ffrct['year'] < synthetic.END, 'HCPCS_Cd']) == {'0504T'}
    assert set(df.loc[df['procedure_category'] == config.CARDIAC_CT_LABEL, 'HCPCS_Cd']) == {'75572'}
    assert set(df.loc[df['procedure_category'] == config.FFR_LABEL, 'HCPCS_Cd']) == {'93571'}
    trend = claims.comparator_trend(df)
    assert len(trend) == len(synthetic.YEARS) * 5


def test_tavr_cosurgeon_split(con):
    """One row per year; groups sum to the total; procedures = total ÷ 2. Synthetic TAVR is cardiology-only, so no surgery."""
    split = claims.tavr_cosurgeon_split(con)
    assert list(split.columns) == ['year', 'cardiology', 'surgery', 'other', 'total_services', 'cardiology_to_surgery_ratio', 'procedures_est']
    assert list(split['year']) == synthetic.YEARS
    assert (split[['cardiology', 'surgery', 'other']].sum(axis=1) == split['total_services']).all()
    assert (split['surgery'] == 0).all() and split['cardiology_to_surgery_ratio'].isna().all()
    assert (split['procedures_est'] * config.TAVR_SERVICES_PER_PROCEDURE == split['total_services']).all()
    tavr = claims.load_comparators(con, {config.TAVR_LABEL: config.TAVR_CODES})
    assert split['total_services'].sum() == tavr['Tot_Srvcs'].sum()


def test_ruca_threshold_matches_numeric_comparison(con):
    """VARCHAR RUCA is compared numerically: ≤3 Urban, >3 Rural."""
    df = claims.load_detail(con)
    raw = con.execute(f"SELECT DISTINCT Rndrng_NPI, Rndrng_Prvdr_RUCA FROM {config.CLAIMS_TABLE} "
                      f"WHERE {config.CARDIAC_HCPCS_WHERE}").fetchdf()
    merged = df.merge(raw, on='Rndrng_NPI')
    for ruca, label in [('1', 'Urban'), ('2.0', 'Urban'), ('3', 'Urban'), ('4.1', 'Rural'), ('10', 'Rural')]:
        assert set(merged.loc[merged['Rndrng_Prvdr_RUCA'] == ruca, 'rural_urban']) == {label}
    assert set(merged.loc[merged['Rndrng_Prvdr_RUCA'].isna(), 'rural_urban']) == {'Unknown'}


def test_aggregate_segments_drops_unknown_and_logs(con):
    """Segment aggregates exclude Unknown RUCA and log the services dropped."""
    audit.FILTER_LOG.clear()
    agg = claims.aggregate_segments(claims.load_detail(con))
    assert 'Unknown' not in set(agg['rural_urban'])
    assert set(agg['segment']) <= {'Urban / Office', 'Urban / Facility', 'Rural / Office', 'Rural / Facility'}
    log = audit.FILTER_LOG[-1]
    assert log['unit'] == 'services' and log['dropped'] > 0
    detail = claims.load_detail(con)
    trend = claims.national_trend(detail)
    assert set(trend['year']) == set(synthetic.YEARS)
    # The national series keeps the unknown-RUCA rows the segment aggregates drop (user decision 2026-12-27).
    assert trend['total_services'].sum() == detail['Tot_Srvcs'].sum() > agg['total_services'].sum()


def _raw_ab2():
    """A tiny raw AB 2 sheet (2023 layout): preamble, header row, junk rows and a territory; FFS in column 4."""
    return pd.DataFrame([['Total Medicare Enrollment', None, None, None, None], ['Calendar Year 2023', None, None, None, None],
                         ['Area of Residence', 'State Population¹', 'Total Medicare Enrollment', 'x', 'Original Medicare Enrollment'],
                         ['BLANK', None, None, None, None], ['United States²', 1, 2, 3, 99],
                         ['Alabama', 1, 2, 3, 900_000], ['Alaska', 1, 2, 3, '80000'],
                         ['Puerto Rico', 1, 2, 3, 500], ['Notes: blah', None, None, None, None]])


def test_parse_enrollment_ab2_layout():
    """Finds the FFS column by header; keeps states, drops preamble/total/notes rows and territories, converts FFS to int."""
    out = enrollment.parse_enrollment(_raw_ab2(), 2023)
    assert out.to_dict('records') == [{'year': 2023, 'state': 'AL', 'ffs': 900000}, {'year': 2023, 'state': 'AK', 'ffs': 80000}]


def test_parse_enrollment_ab14_layout_with_extra_columns():
    """AB 14 layout (2018/2024): 'Total Original Medicare Enrollees' in column 1, more columns than needed, 'All Areas' row."""
    raw = pd.DataFrame([['MDCR ENROLL AB 14', None, None, None, None, None],
                        ['Area of Residence', 'Total Original Medicare Enrollees', 'Total Aged', 'Aged Without ESRD', 'extra', 'more'],
                        ['All Areas', 9, 1, 2, 'x', 'y'], ['Texas', 3_000_000, 1, 2, 'extra', 'more'], ['Guam', 10, 1, 2, 'x', 'y']])
    out = enrollment.parse_enrollment(raw, 2024)
    assert out.to_dict('records') == [{'year': 2024, 'state': 'TX', 'ffs': 3000000}]


def test_parse_enrollment_ignores_title_in_first_column():
    """The AB 14 title cell 'Original Medicare Enrollment' (column 0) is not mistaken for the AB 2 FFS header."""
    raw = pd.DataFrame([['Original Medicare Enrollment', None, None], ['Calendar Year 2024', None, None],
                        ['Area of Residence', 'Total Original Medicare Enrollees', 'Total Aged'], ['Ohio', 1_100_000, 5]])
    assert enrollment.parse_enrollment(raw, 2024).to_dict('records') == [{'year': 2024, 'state': 'OH', 'ffs': 1100000}]


def test_parse_enrollment_without_known_header_fails():
    """A sheet without either known FFS header is refused instead of guessing a column."""
    with pytest.raises(ValueError, match='No column headed'):
        enrollment.parse_enrollment(pd.DataFrame([['Area of Residence', 'Something else'], ['Texas', 5]]), 2024)


def test_enrollment_sheet_prefers_ab14(tmp_path):
    """In a multi-sheet CMS workbook the AB 14 sheet is chosen; a single-sheet workbook uses its only sheet."""
    multi, single = tmp_path / 'multi.xlsx', tmp_path / 'single.xlsx'
    with pd.ExcelWriter(multi) as xw:
        for name in ('Table of Contents', 'MDCR ENROLL AB 13_CPS', 'MDCR ENROLL AB 14_CPS'):
            pd.DataFrame([[1]]).to_excel(xw, sheet_name=name, index=False)
    pd.DataFrame([[1]]).to_excel(single, sheet_name='Sheet1', index=False)
    assert enrollment.enrollment_sheet(multi) == 'MDCR ENROLL AB 14_CPS' and enrollment.enrollment_sheet(single) == 'Sheet1'


def test_load_state_ffs(con):
    """Returns {state: ffs} for a year and fails for a missing year."""
    ffs = enrollment.load_state_ffs(con, config.END_YEAR)
    assert len(ffs) == 51 and all(isinstance(v, int) for v in ffs.values())
    with pytest.raises(ValueError):
        enrollment.load_state_ffs(con, 1999)


def test_gv_demographics_resolution_and_cleaning(con):
    """States resolved from name, postal code or FIPS; fractions → %; territories, age bands and other years dropped."""
    demo = demographics.load_gv_demographics(con, config.END_YEAR)
    assert len(demo) == 51 and set(demo['state']) == set(synthetic.STATES)
    assert demo['pct_female'].between(40, 70).all()
    assert demo['mean_age'].between(60, 80).all()


def test_gv_missing_year(con):
    """Asking for a year not in the file fails with the available years."""
    with pytest.raises(ValueError, match='not in GV PUF'):
        demographics.load_gv_demographics(con, 1990)


def test_num_parses_cms_text():
    """Percent signs, thousands separators and suppression markers are handled."""
    out = demographics._num(pd.Series(['12.5%', '1,234', '*', '.', '', 'x']))
    assert out.iloc[0] == 12.5 and out.iloc[1] == 1234
    assert out.iloc[2:].isna().all()


def test_cta_density_frames(con):
    """Density frames drop states lacking enrollment (AA) or specialty billers (AK/SD, DE/WY) and carry demographics."""
    ffs = enrollment.load_state_ffs(con, config.END_YEAR)
    demo = demographics.load_gv_demographics(con, config.END_YEAR)
    frames = providers.load_cta_density_frames(con, ffs, demo)
    assert len(frames['all']) == 51 and 'AA' not in set(frames['all']['state'])
    assert not set(frames['rad']['state']) & synthetic.NO_RAD
    assert not set(frames['card']['state']) & synthetic.NO_CARD
    for k, col in [('all', 'npis_per_100k'), ('rad', 'rad_npis_per_100k'), ('card', 'card_npis_per_100k')]:
        f = frames[k]
        assert (f[col] > 0).all() and f['mean_age'].notna().all()
        assert np.allclose(f['rate_per_1000'], f['total_services'] / f['ffs_enrollment'] * 1000)


def test_workforce_density_frames_count_whole_specialties(con):
    """Workforce exposure counts every radiologist/cardiologist billing anything (not just CTA), excludes other
    specialties, and keeps the same CTA outcome as the main models."""
    ffs = enrollment.load_state_ffs(con, config.END_YEAR)
    demo = demographics.load_gv_demographics(con, config.END_YEAR)
    wf = providers.load_workforce_density_frames(con, ffs, demo)
    main = providers.load_cta_density_frames(con, ffs, demo)
    assert len(wf['all']) == 51 and 'AA' not in set(wf['all']['state'])
    assert not set(wf['rad']['state']) & synthetic.NO_RAD and not set(wf['card']['state']) & synthetic.NO_CARD
    direct = con.execute(f"""SELECT Rndrng_Prvdr_State_Abrvtn s, COUNT(DISTINCT Rndrng_NPI) n FROM {config.CLAIMS_TABLE}
        WHERE year={config.END_YEAR} AND Rndrng_Prvdr_Type IN {config.RAD_TYPES + config.CARD_TYPES} GROUP BY s""").fetchdf()
    got = wf['all'].set_index('state')['wf_unique_npis']
    assert all(got[s] == n for s, n in zip(direct['s'], direct['n']) if s in got.index)   # Internal Medicine excluded
    m = main['all'].set_index('state')['total_services']
    assert np.allclose(wf['all'].set_index('state').loc[m.index, 'total_services'], m)     # same outcome as Figure 8
    for k, col in [('all', 'wf_npis_per_100k'), ('rad', 'wf_rad_npis_per_100k'), ('card', 'wf_card_npis_per_100k')]:
        assert (wf[k][col] > 0).all() and wf[k]['mean_age'].notna().all()


def test_workforce_density_frames_for_2018(con):
    """year=2018 uses 2018 claims for both the workforce and the CTA outcome (workforce_density_by_year)."""
    ffs, demo = enrollment.load_state_ffs(con, 2018), demographics.load_gv_demographics(con, 2018)
    wf = providers.load_workforce_density_frames(con, ffs, demo, year=2018)
    cta18 = con.execute(f"""SELECT SUM(Tot_Srvcs) FROM {config.CLAIMS_TABLE} WHERE year=2018 AND HCPCS_Cd='75574'
        AND Rndrng_Prvdr_State_Abrvtn IN (SELECT DISTINCT state FROM {config.ENROLLMENT_TABLE} WHERE year=2018)""").fetchone()[0]
    assert wf['all']['total_services'].sum() == pytest.approx(cta18) and wf['all']['mean_age'].notna().all()
    assert providers.national_workforce_counts(con, 2018)['all'] > 0


def test_national_workforce_counts(con):
    """National workforce counts: each NPI once; radiologists + cardiologists add up to the combined count."""
    n = providers.national_workforce_counts(con)
    assert n['rad'] > 0 and n['card'] > 0 and n['rad'] + n['card'] == n['all']


def test_national_counts_deduplicate_multistate_npis(con):
    """National unique NPI counts never exceed the sum of per-state counts; specialty counts ≤ all."""
    n = providers.national_physician_counts(con)
    assert n['rad'] + n['card'] <= n['all'] and n['rad'] > 0 and n['card'] > 0


def test_states_without_billers(con, capsys):
    """Missing-biller report lists exactly the synthetic gaps."""
    ffs = enrollment.load_state_ffs(con, config.END_YEAR)
    frames = providers.load_cta_density_frames(con, ffs, demographics.load_gv_demographics(con, config.END_YEAR))
    missing = providers.report_states_without_billers(ffs, frames)
    assert missing['all'] == [] and set(missing['rad']) == synthetic.NO_RAD and set(missing['card']) == synthetic.NO_CARD
    assert 'ZERO CTA-BILLING' in capsys.readouterr().out


def test_fig1_context_loads_resting_tte(con):
    """The Figure 1 context loader returns only resting-TTE codes under the TTE label, with one trend row per year."""
    audit.FILTER_LOG.clear()
    df = claims.load_comparators(con, config.FIG1_CONTEXT)
    assert set(df['procedure_category']) == {config.TTE_LABEL}
    assert set(df['HCPCS_Cd']) <= set(config.TTE_CODES) and 'PR' not in set(df['state'])
    assert any(f['filter'] == f'{config.TTE_LABEL} rows, excluding territories/invalid states' for f in audit.FILTER_LOG)
    trend = claims.comparator_trend(df)
    assert len(trend) == len(synthetic.YEARS) and trend['total_services'].sum() == df['Tot_Srvcs'].sum()
