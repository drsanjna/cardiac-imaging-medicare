"""Analysis: rates, change summary, market share, state tables, Table 1, and the NB density models."""
import numpy as np
import pandas as pd
import pytest

from cardiac_imaging import audit, config
from cardiac_imaging.analysis import nb_models, rates, tables
from cardiac_imaging.loaders import claims
from cardiac_imaging import style
from cardiac_imaging.style import PROC_ORDER


def _trend():
    """Year × modality totals with simple known numbers."""
    rows = []
    for y in range(config.BASE_YEAR, config.END_YEAR + 1):
        for i, p in enumerate(PROC_ORDER):
            rows.append(dict(year=y, procedure_category=p, total_services=1000.0 * (i + 1) * (1 + 0.1 * (y - 2018))))
    return pd.DataFrame(rows)


def test_decompose_rate_per_1000():
    """Rate = services / national FFS enrollment × 1000."""
    d = rates.decompose(_trend())
    row = d[(d['year'] == 2020) & (d['procedure_category'] == 'Stress Echo')].iloc[0]
    assert row['enrollment'] == config.MEDICARE_ENROLLMENT[2020]
    assert row['rate_per_1000'] == pytest.approx(row['total_services'] / row['enrollment'] * 1000)


def test_change_summary_matches_hand_calculation():
    """BASE→END % change computed per modality; enrollment change identical for all."""
    cs = rates.change_summary(rates.decompose(_trend()))
    assert list(cs.index) == PROC_ORDER
    assert cs.loc['Stress Echo', 'volume_pct'] == pytest.approx(10.0 * (config.END_YEAR - config.BASE_YEAR))   # _trend grows 10%/yr
    enr = config.MEDICARE_ENROLLMENT
    assert cs['enrollment_pct'].nunique() == 1
    b, e = config.BASE_YEAR, config.END_YEAR
    assert cs.loc['SPECT MPI', 'enrollment_pct'] == pytest.approx((enr[e] - enr[b]) / enr[b] * 100)
    growth = 1 + 0.1 * (e - b)                                       # _trend grows 10%/yr
    expected_rate = ((growth / enr[e]) / (1 / enr[b]) - 1) * 100
    assert cs.loc['Cardiac PET', 'rate_pct'] == pytest.approx(expected_rate)


def test_change_summary_adds_ica_after_imaging_modalities():
    """With ICA in the trend, it is the last row of the change summary; imaging rows are unchanged."""
    ica = pd.DataFrame([dict(year=y, procedure_category=config.ICA_LABEL, total_services=500.0) for y in range(config.BASE_YEAR, config.END_YEAR + 1)])
    base = rates.change_summary(rates.decompose(_trend()))
    cs = rates.change_summary(rates.decompose(pd.concat([_trend(), ica], ignore_index=True)))
    assert list(cs.index) == PROC_ORDER + [config.ICA_LABEL]
    assert cs.loc[config.ICA_LABEL, 'volume_pct'] == pytest.approx(0)
    pd.testing.assert_frame_equal(cs.loc[PROC_ORDER], base)


def test_rate_deltas_keep_missing_states_missing_by_default():
    """A state absent in one year gets no delta (not end − 0) by default; missing_as_zero=True restores the 0 fill."""
    end = pd.DataFrame(dict(state=['AA', 'BB'], procedure_category='TAVR', rate_per_1000=[2.0, 3.0]))
    base = pd.DataFrame(dict(state=['AA', 'CC'], procedure_category='TAVR', rate_per_1000=[1.5, 0.4]))
    d = rates.rate_deltas(end, base).set_index('state')
    assert d.loc['AA', 'rate_delta'] == 0.5
    assert pd.isna(d.loc['BB', 'rate_delta']) and pd.isna(d.loc['BB', f'rate_per_1000_{config.BASE_YEAR}'])   # no base-year rows
    assert pd.isna(d.loc['CC', 'rate_delta']) and pd.isna(d.loc['CC', f'rate_per_1000_{config.END_YEAR}'])    # no end-year rows
    z = rates.rate_deltas(end, base, missing_as_zero=True).set_index('state')
    assert z.loc['BB', 'rate_delta'] == 3.0 and z.loc['CC', 'rate_delta'] == -0.4


def test_print_change_summary_format(capsys):
    """Console table keeps its original layout."""
    rates.print_change_summary(rates.decompose(_trend()))
    out = capsys.readouterr().out
    assert f'{config.BASE_YEAR} → {config.END_YEAR} Change Summary' in out and 'Cardiac CTA' in out
    assert f'+{10.0 * (config.END_YEAR - config.BASE_YEAR):.1f}%' in out


def test_market_shares_sum_to_100(con):
    """Each segment's yearly shares sum to 100; national shares add Traditional + Advanced."""
    agg = claims.aggregate_segments(claims.load_detail(con))
    for seg, pct in rates.market_share_by_segment(agg).items():
        assert np.allclose(pct.sum(axis=1), 100), seg
    nat = rates.national_market_share(claims.national_trend(claims.load_detail(con)))
    assert np.allclose(nat['Traditional'] + nat['Advanced'], 100)


def test_state_rates_and_deltas():
    """State rates drop states without (or with zero) enrollment, log them, and a state missing a year has no delta."""
    detail = pd.DataFrame(dict(state=['AL', 'AL', 'AK', 'AA', 'ZZ'], procedure_category=['Stress Echo', 'SPECT MPI', 'Stress Echo', 'Stress Echo', 'Stress Echo'],
                               Tot_Srvcs=[100.0, 50.0, 10.0, 5.0, 1.0]))
    audit.FILTER_LOG.clear()
    r = rates.compute_state_rates(detail, {'AL': 1000, 'AK': 0, 'ZZ': None})
    assert set(r['state']) == {'AL'}
    assert r.loc[r['procedure_category'] == 'Stress Echo', 'rate_per_1000'].iloc[0] == pytest.approx(100.0)
    assert set(audit.FILTER_LOG[-1]['dropped_items'].split(', ')) == {'AA', 'AK', 'ZZ'}
    base = r.copy()
    base['rate_per_1000'] = 50.0
    end = pd.concat([r, pd.DataFrame([dict(state='TX', procedure_category='Stress Echo', rate_per_1000=7.0)])])
    d = rates.rate_deltas(end, base)
    assert pd.isna(d.loc[d['state'] == 'TX', 'rate_delta'].iloc[0])                       # TX absent in the base year
    assert d.loc[(d['state'] == 'AL') & (d['procedure_category'] == 'Stress Echo'), 'rate_delta'].iloc[0] == pytest.approx(50.0)


def test_state_summary_table_sorted():
    """All Cardiac = sum of modality rates, sorted descending."""
    sr = pd.DataFrame(dict(state=['A', 'A', 'B'], procedure_category=['Stress Echo', 'SPECT MPI', 'Stress Echo'], rate_per_1000=[1.0, 2.0, 5.0]))
    t = rates.state_summary_table(sr)
    assert list(t.index) == ['B', 'A'] and t.loc['A', 'All Cardiac'] == pytest.approx(3.0)


def test_table1_shares(con):
    """Specialty shares sum to 100 per modality; CTA shares come straight from Table 1."""
    t1 = tables.specialty_distribution(con)
    assert list(t1.index) == PROC_ORDER
    assert np.allclose(t1[['Cardiology %', 'Radiology %', 'Other %']].sum(axis=1), 100)
    rad, card = tables.cta_shares(t1)
    assert rad == t1.loc['Cardiac CTA', 'Radiology %'] and card == t1.loc['Cardiac CTA', 'Cardiology %']


def _nb_data(n=60, irr=1.2, seed=3):
    """Simulated state data with a known density IRR (NB2)."""
    rng = np.random.default_rng(seed)
    dens = rng.uniform(1, 10, n)
    ffs = rng.integers(100_000, 2_000_000, n).astype(float)
    mu = ffs / 1000 * 0.5 * irr ** dens
    counts = rng.negative_binomial(5, 5 / (5 + mu))
    return pd.DataFrame(dict(state=[f'S{i}' for i in range(n)], total_services=counts, ffs_enrollment=ffs, dens=dens,
                             mean_age=rng.normal(72, 1, n), pct_female=rng.normal(54, 1, n),
                             rate_per_1000=counts / ffs * 1000))


def test_nb_recovers_known_irr():
    """The adjusted density IRR is close to the simulated truth and its CI contains it."""
    fit = nb_models.fit_density_models(_nb_data(), 'dens', 'density')
    irr, lo, hi, p = fit['irr_adj']
    assert lo < 1.2 < hi and abs(irr - 1.2) < 0.06 and p < 0.001
    assert fit['ncoef_adj'] == 4 and set(fit['vifs']) == {'density', 'mean_age_z', 'pct_female_z'}
    assert fit['alpha_adj'] > 0


def test_irr_per_sd_rescales_point_and_ci():
    """Per-SD IRR = per-unit IRR ** SD for the point and both CI bounds; p is unchanged."""
    out = nb_models.irr_per_sd((1.01, 1.005, 1.02, 0.03), 50)
    assert out[0] == pytest.approx(1.01 ** 50) and out[1] == pytest.approx(1.005 ** 50)
    assert out[2] == pytest.approx(1.02 ** 50) and out[3] == 0.03


def test_irr_and_partial_curve_properties():
    """CIs bracket the estimate; the partial curve rises with density when IRR > 1 and its band contains it."""
    fit = nb_models.fit_density_models(_nb_data(), 'dens', 'density')
    for i in range(4):
        irr, lo, hi, _ = nb_models.irr_at(fit['res_adj'], i)
        assert lo <= irr <= hi
    grid = np.linspace(1, 10, 20)
    mid, lo, hi = nb_models.density_partial_curve(fit['res_adj'], grid, fit['ncoef_adj'])
    assert np.all(np.diff(mid) > 0) and np.all(lo <= mid) and np.all(mid <= hi)


def test_nb_requires_ten_states():
    """Fewer than 10 states with demographics is refused."""
    with pytest.raises(ValueError, match='Only'):
        nb_models.fit_density_models(_nb_data(n=9), 'dens', 'density')


def test_results_table_and_report(capsys):
    """results_table has one row per model with adjusted and unadjusted IRRs; the report prints the key lines."""
    fit = nb_models.fit_density_models(_nb_data(), 'dens', 'density')
    res = {'all': dict(irr_un=fit['irr_un'], irr_adj=fit['irr_adj'], n=60, n_physicians=123)}
    t = nb_models.results_table(res, {'all': 'All'})
    assert list(t.index) == ['All'] and t.loc['All', 'physicians'] == 123
    assert {'IRR adjusted', 'CI low (adj)', 'p (unadj)'} <= set(t.columns)
    nb_models.print_model_report(fit, 'Title', 123, 2023)
    out = capsys.readouterr().out
    assert 'DENSITY IRR — adjusted' in out and 'VIF:' in out


def test_comparator_map_notes_states_without_base_year(monkeypatch):
    """The map footnote names states with no 2018 rows; they are passed through without a delta."""
    from cardiac_imaging.figures import choropleths
    seen = {}
    monkeypatch.setattr(choropleths, 'plot_one_state_map', lambda proc, n, r18, r23, d, note='', **kw: seen.update(note=note))
    r23 = pd.DataFrame(dict(state=['AA', 'WY'], procedure_category='TAVR', rate_per_1000=[2.0, 3.0]))
    r18 = r23.iloc[:1]
    choropleths.plot_comparator_state_maps('TAVR', 11, 'TAVR note.', r18, r23, rates.rate_deltas(r23, r18, False))
    clause_2018 = seen['note'].split('No 2018 rows for ')[1].split(' (')[0]
    assert seen['note'].startswith('TAVR note.') and 'WY' in clause_2018.split(', ')


def _wf(states, npis, cta, ffs):
    """Minimal workforce frame (as load_workforce_density_frames returns) for change tests."""
    d = pd.DataFrame(dict(state=states, wf_unique_npis=npis, total_services=cta, ffs_enrollment=ffs))
    d['wf_npis_per_100k'] = d['wf_unique_npis'] / d['ffs_enrollment'] * 1e5
    d['rate_per_1000'] = d['total_services'] / d['ffs_enrollment'] * 1e3
    return d


def test_change_frame_computes_state_changes():
    """Δ density, Δ rate and % changes per state; states missing from the base year are dropped and logged."""
    from cardiac_imaging.analysis import change
    audit.FILTER_LOG.clear()
    end = _wf(['AA', 'BB', 'CC'], [120, 90, 50], [300, 100, 80], [100_000, 80_000, 60_000])
    base = _wf(['AA', 'BB'], [100, 90], [200, 100], [100_000, 100_000])
    df = change.change_frame(end, base, 2023, 2018).set_index('state')
    assert list(df.index) == ['BB', 'AA']                                      # sorted by Δ density, CC dropped
    assert df.loc['AA', 'd_density'] == pytest.approx(20) and df.loc['AA', 'd_rate'] == pytest.approx(1.0)
    assert df.loc['BB', 'pct_physicians'] == pytest.approx(0) and df.loc['BB', 'pct_ffs'] == pytest.approx(-20)
    assert any('present in both years' in f['filter'] and f['dropped'] == 1 for f in audit.FILTER_LOG)


def test_change_count_model_recovers_elasticity():
    """With CTA ∝ physicians^1.5 and FFS changes unrelated, the count model returns an elasticity near 1.5."""
    from cardiac_imaging.analysis import change
    rng = np.random.default_rng(3)
    n = 40
    states = [f'S{i}' for i in range(n)]
    npi18 = rng.integers(200, 2000, n); g = rng.uniform(0.8, 1.3, n); ffs18 = rng.integers(100_000, 900_000, n)
    cta18 = npi18 * 2.0
    end = _wf(states, (npi18 * g).round(), cta18 * g ** 1.5 * rng.lognormal(0, 0.02, n), ffs18 * rng.uniform(0.8, 1.1, n))
    base = _wf(states, npi18, cta18, ffs18)
    fits = change.fit_change_models(change.change_frame(end, base, 2023, 2018), 2023, 2018)
    assert fits['count model']['elasticity'][0] == pytest.approx(1.5, abs=0.1)
    t = change.change_results_table(fits)
    assert len(t) == 3 and t['states'].iloc[0] == n


def test_comparator_map_greys_every_panel_without_data(monkeypatch):
    """With grey_all_missing, states lacking data in a panel (either year) are named in the note and drawn grey."""
    from cardiac_imaging.figures import choropleths
    seen = {}
    monkeypatch.setattr(choropleths, 'save_plotly', lambda fig, *a, **k: seen.update(fig=fig))
    r23 = pd.DataFrame(dict(state=['AL', 'AK'], procedure_category='CACS', rate_per_1000=[2.0, 3.0]))
    r18 = pd.DataFrame(dict(state=['AL', 'ME'], procedure_category='CACS', rate_per_1000=[1.0, 1.5]))
    choropleths.plot_comparator_state_maps('CACS', 12, 'CACS note.', r18, r23, rates.rate_deltas(r23, r18, False))
    fig = seen['fig']
    grey = [t for t in fig.data if t.colorscale and t.colorscale[0][1] == choropleths.NO_DATA_GREY]
    assert len(grey) == 3                                       # one grey layer per panel
    assert 'ME' in grey[1].locations and 'AK' in grey[0].locations and 'AL' not in grey[2].locations
    note = fig.layout.annotations[-1].text
    assert f'No {config.BASE_YEAR} rows for' in note and f'No {config.END_YEAR} rows for' in note


def test_state_rate_dispersion_hand_calculation():
    """Median, IQR and P90/P10 per modality and year from the deltas frame; P90/P10 is NaN when P10 is 0."""
    end = pd.DataFrame(dict(state=list('ABCDE'), procedure_category='Cardiac CTA', rate_per_1000=[1, 2, 3, 4, 10.0]))
    base = end.assign(rate_per_1000=[0, 0, 1, 2, 2.0])
    disp = rates.state_rate_dispersion(rates.rate_deltas(end, base, y1=2024, y0=2018), y0=2018, y1=2024)
    r = disp.loc[('Cardiac CTA', 2024)]
    assert r['states'] == 5 and r['median'] == 3 and r['IQR'] == pytest.approx(2) and r['Q1'] == 2 and r['Q3'] == 4
    assert r['P90/P10'] == pytest.approx(np.percentile([1, 2, 3, 4, 10], 90) / np.percentile([1, 2, 3, 4, 10], 10))
    assert np.isnan(disp.loc[('Cardiac CTA', 2018), 'P90/P10'])          # P10 = 0 → ratio undefined


def test_state_rate_dispersion_leaves_out_states_missing_a_year():
    """A state with no rows in a year is not a 0 in that year's distribution and is not counted in `states`."""
    end = pd.DataFrame(dict(state=list('ABCDEF'), procedure_category='Cardiac PET', rate_per_1000=[1, 2, 3, 4, 5, 6.0]))
    base = pd.DataFrame(dict(state=list('ABCDE'), procedure_category='Cardiac PET', rate_per_1000=[2, 2, 2, 2, 2.0]))
    disp = rates.state_rate_dispersion(rates.rate_deltas(end, base, y1=2024, y0=2018), y0=2018, y1=2024)
    assert disp.loc[('Cardiac PET', 2018), 'states'] == 5 and disp.loc[('Cardiac PET', 2024), 'states'] == 6
    assert disp.loc[('Cardiac PET', 2018), 'min'] == 2 and disp.loc[('Cardiac PET', 2018), 'median'] == 2   # F is not a 0


def test_partial_regression_frame_matches_count_model():
    """Frisch–Waugh: the slope of the y-residuals on the x-residuals (through the origin) equals the model's elasticity."""
    from cardiac_imaging.analysis import change
    rng = np.random.default_rng(7)
    n = 30
    states = [f'S{i}' for i in range(n)]
    npi18 = rng.integers(200, 2000, n); g = rng.uniform(0.8, 1.3, n); ffs18 = rng.integers(100_000, 900_000, n)
    end = _wf(states, (npi18 * g).round(), npi18 * 2.0 * g ** 1.2 * rng.lognormal(0, 0.1, n), ffs18 * rng.uniform(0.8, 1.1, n))
    base = _wf(states, npi18, npi18 * 2.0, ffs18)
    base.loc[0, 'total_services'] = 0                                      # one state without CTA in the base year
    df = change.change_frame(end, base, 2024, 2018)
    fits = change.fit_change_models(df, 2024, 2018)
    pr = change.partial_regression_frame(df, fits, 2024, 2018)
    assert len(pr) == n - 1 == fits['count model']['n'] and 'S0' not in set(pr['state'])
    slope = float(np.sum(pr['x_resid'] * pr['y_resid']) / np.sum(pr['x_resid'] ** 2))
    assert slope == pytest.approx(fits['count model']['elasticity'][0], rel=1e-9)
    assert abs(pr['x_resid'].mean()) < 1e-9 and abs(pr['y_resid'].mean()) < 1e-9   # residuals of a fit with intercept


def test_rate_trends_draws_one_line_per_procedure(monkeypatch):
    """Figure 8: each present procedure gets a line in FIG8_PROCS order; a procedure missing from the frame is skipped."""
    from cardiac_imaging.figures import rate_trends
    seen = {}
    monkeypatch.setattr(rate_trends, 'save_pub_fig', lambda fig, *a, **k: seen.update(fig=fig))
    rows = [dict(year=y, procedure_category=p, rate_per_1000=r * (1 + 0.2 * (y - 2018)))
            for y in range(2018, 2025) for p, r in [(config.CARDIAC_CT_LABEL, 0.5), ('Cardiac CTA', 1.5), (config.TAVR_LABEL, 1.7)]]
    present = rate_trends.plot_rate_trends(pd.DataFrame(rows))
    assert present == ['Cardiac CTA', config.TAVR_LABEL, config.CARDIAC_CT_LABEL]
    ax = seen['fig'].axes[0]
    assert len(ax.get_lines()) == 3 and [t.get_text() for t in ax.get_legend().get_texts()] == \
        [rate_trends.TITLES[p] for p in present]
    assert ax.get_ylabel().startswith('Rate per 1000') and 'services ÷ 2' in rate_trends.TITLES[config.TAVR_LABEL]
    assert ax.get_title() == ''   # legends live in the manuscript, not the image


def test_ffr_figure_draws_both_series(monkeypatch):
    """FFR figure: invasive FFR and FFR-CT lines, services axis, its own file stem."""
    from cardiac_imaging.figures import rate_trends
    seen = {}
    monkeypatch.setattr(rate_trends, 'save_pub_fig', lambda fig, fname, *a, **k: seen.update(fig=fig, fname=fname))
    rows = [dict(year=y, procedure_category=p, rate_per_1000=r) for y in range(2018, 2025)
            for p, r in [(config.FFR_LABEL, 1.2), (config.FFRCT_LABEL, 0.1), ('Cardiac CTA', 5.0)]]
    present = rate_trends.plot_ffr_trends(pd.DataFrame(rows))
    assert present == [config.FFR_LABEL, config.FFRCT_LABEL] and seen['fname'] == f'figure{style.FFR_FIG_NUM}_ffr_ffrct_rates'
    ax = seen['fig'].axes[0]
    assert len(ax.get_lines()) == 3 and ax.get_ylabel().startswith('Services') and ax.get_title() == ''
    marker = ax.get_lines()[2]   # dashed line just before 2024 marks the FFR-CT code change (0501T/0504T → 75580)
    assert marker.get_xdata()[0] == 2023.5 and 'code change' in ' '.join(t.get_text() for t in ax.texts)


def test_services_to_procedures_halves_tavr_only():
    """TAVR services ÷ 2 → procedures; every other series is unchanged and labelled services."""
    trend = pd.DataFrame(dict(year=[2018, 2018, 2018], procedure_category=[config.TAVR_LABEL, config.CACS_LABEL, 'Cardiac CTA'],
                              total_services=[100.0, 40.0, 10.0]))
    out = rates.services_to_procedures(trend)
    assert list(out['total_services']) == [50.0, 40.0, 10.0] and list(out['unit']) == ['procedures', 'services', 'services']
    assert list(trend['total_services']) == [100.0, 40.0, 10.0]      # input not mutated
    assert rates.decompose(out).loc[0, 'rate_per_1000'] == pytest.approx(50 / config.MEDICARE_ENROLLMENT[2018] * 1000)


def test_change_summary_places_resting_tte_first_and_comparators_last():
    """Resting TTE leads the change summary, the five modalities follow, ICA is last; modality rows are unchanged."""
    years = range(config.BASE_YEAR, config.END_YEAR + 1)
    tte = pd.DataFrame([dict(year=y, procedure_category=config.TTE_LABEL, total_services=7000.0 + 10 * (y - 2018)) for y in years])
    ica = pd.DataFrame([dict(year=y, procedure_category=config.ICA_LABEL, total_services=500.0) for y in years])
    base = rates.change_summary(rates.decompose(_trend()))
    cs = rates.change_summary(rates.decompose(pd.concat([_trend(), ica, tte], ignore_index=True)))
    assert list(cs.index) == [config.TTE_LABEL] + PROC_ORDER + [config.ICA_LABEL]
    pd.testing.assert_frame_equal(cs.loc[PROC_ORDER], base)
    assert cs.loc[config.TTE_LABEL, 'volume_pct'] == pytest.approx(10 * (config.END_YEAR - config.BASE_YEAR) / 7000 * 100)


def _five_modality_rates(scale=1.0):
    """State rates for all five modalities over four states, rate ∝ scale (so two years differ)."""
    rows = []
    for i, proc in enumerate(PROC_ORDER):
        for j, st in enumerate(['AL', 'AK', 'ME', 'WY']):
            rows.append(dict(state=st, procedure_category=proc, rate_per_1000=scale * (i + 1) * (j + 1) * 0.7))
    return pd.DataFrame(rows)


def test_all_modalities_panel_shares_one_log_scale(monkeypatch):
    """S6: every modality trace carries the same log10 zmin/zmax, one colour bar is shown, ticks are in rate units."""
    from cardiac_imaging.figures import choropleths
    seen = {}
    monkeypatch.setattr(choropleths, 'save_plotly', lambda fig, *a, **k: seen.update(fig=fig))
    r = _five_modality_rates()
    choropleths.plot_all_modalities_panel(r)
    green = [t for t in seen['fig'].data if t.colorscale[-1][1] == style.GREEN_SCALE[-1][1]]   # green, not the Figure 2 purple
    grey = [t for t in seen['fig'].data if t.colorscale[-1][1] == choropleths.NO_DATA_GREY]
    assert len(green) == 5 and len(grey) == 5   # one data trace and one no-data (grey) trace per modality
    assert all(set(g.locations) == set(choropleths.ALL_STATES) - set(d.locations) for g, d in zip(grey, green))
    traces = green
    zmin, zmax = traces[0].zmin, traces[0].zmax
    assert zmin == pytest.approx(np.log10(r['rate_per_1000'].min())) and zmax == pytest.approx(np.log10(r['rate_per_1000'].max()))
    assert all(t.zmin == zmin and t.zmax == zmax for t in traces)
    assert sum(bool(t.showscale) for t in traces) == 1
    assert list(traces[0].colorbar.ticktext) == ['1', '2', '5', '10']        # 0.7 … 14 per 1,000 → ticks inside that range
    assert np.allclose(traces[0].colorbar.tickvals, np.log10([1, 2, 5, 10]))
    assert traces[2].z[0] == pytest.approx(np.log10(r['rate_per_1000'].iloc[8]))


def test_shared_log_scale_ignores_zero_rates():
    """A zero rate has no log; it is left out of the scale rather than breaking it."""
    from cardiac_imaging.figures import choropleths
    zmin, zmax, vals, text = choropleths.shared_log_scale([0, 0.5, 50])
    assert zmin == pytest.approx(np.log10(0.5)) and zmax == pytest.approx(np.log10(50))
    assert text == ['0.5', '1', '2', '5', '10', '20', '50'] and len(vals) == 7


def test_merged_state_maps_rows_align_with_labels(monkeypatch):
    """Merged Figure 2: one row per modality; row labels sit at the vertical centre of that row's maps, the column
    headers at the top of the first row, and each row has its own rate scale (shared by its two rate maps) and Δ scale."""
    from cardiac_imaging.figures import choropleths
    seen = {}
    monkeypatch.setattr(choropleths, 'save_plotly', lambda fig, *a, **k: seen.update(fig=fig, name=a[0]))
    r18, r24 = _five_modality_rates(1.0), _five_modality_rates(1.5)
    r18 = r18[r18['state'] != 'WY']                                            # WY has no base-year rows
    choropleths.plot_merged_state_maps(r18, r24, rates.rate_deltas(r24, r18, False))
    fig = seen['fig']
    assert seen['name'] == f'{choropleths.MERGED_STEM}.png'
    data = [t for t in fig.data if not (t.colorscale and t.colorscale[0][1] == choropleths.NO_DATA_GREY)]
    grey = [t for t in fig.data if t.colorscale and t.colorscale[0][1] == choropleths.NO_DATA_GREY]
    assert len(data) == 15 and len(grey) == 15   # every panel greys the states it has no rows for (user 2026-12-28)
    assert sum('WY' in list(g.locations) for g in grey) == 10   # WY: grey on the base-year and change panels only
    assert all(set(g.locations) == set(choropleths.ALL_STATES) - set(d.locations) for g, d in zip(grey, data))
    domains = choropleths._geo_domains(fig, 5, 3)
    labels = [a for a in fig.layout.annotations if a.name == 'row_label']
    headers = [a for a in fig.layout.annotations if a.name == 'col_header']
    assert [a.text.split('<br>')[0] for a in labels] == [f'<b>{c}</b>' for c in 'ABCDE']
    for r, a in enumerate(labels, start=1):
        y0, y1 = domains[(r, 1)][1]
        assert a.y == pytest.approx((y0 + y1) / 2) and a.xanchor == 'right'
    assert [h.text for h in headers] == [f'<b>{config.BASE_YEAR}</b>', f'<b>{config.END_YEAR}</b>',
                                         f'<b>Change ({config.END_YEAR} − {config.BASE_YEAR})</b>']
    for c, h in enumerate(headers, start=1):
        (x0, x1), (_, y1) = domains[(1, c)]
        assert h.x == pytest.approx((x0 + x1) / 2) and h.y > y1
    for r in range(5):                                                         # per-row scales and colour bars
        y18, y24, d = data[3 * r], data[3 * r + 1], data[3 * r + 2]
        assert (y18.zmin, y18.zmax) == (y24.zmin, y24.zmax) and y24.zmax == pytest.approx(r24['rate_per_1000'].iloc[4 * r + 3])
        assert not y18.showscale and y24.showscale and d.zmin == -d.zmax
        y0, y1 = domains[(r + 1, 1)][1]
        assert y24.colorbar.y == pytest.approx((y0 + y1) / 2) == pytest.approx(d.colorbar.y)
    assert fig.layout.title.text is None   # the title lives in the legend, not in the image (user 2026-12-28)


def test_market_share_figure_has_no_group_labels(monkeypatch):
    """Figure 6 names the modalities themselves (CTA + CMR + PET); the Advanced/Traditional group words were dropped by the user 2026-12-27."""
    import matplotlib
    matplotlib.use('Agg')
    from cardiac_imaging.figures import market_share
    seen = {}
    monkeypatch.setattr(market_share, 'save_pub_fig', lambda fig, *a, **k: seen.update(fig=fig))
    years = list(range(config.BASE_YEAR, config.END_YEAR + 1))
    pct = pd.DataFrame({p: [20.0] * len(years) for p in PROC_ORDER}, index=pd.Index(years, name='year'))
    market_share.plot_figure2({seg: pct for seg in market_share.SEGMENTS})
    texts = [t.get_text() for t in seen['fig'].findobj(matplotlib.text.Text)]
    joined = ' '.join(texts).lower()
    assert 'advanced' not in joined and 'traditional' not in joined
    assert any('CTA + CMR + PET share (%)' == t for t in texts)
