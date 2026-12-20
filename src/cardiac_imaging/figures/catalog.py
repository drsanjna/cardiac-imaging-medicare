"""Catalog of every output figure: file stem → label, section, title and caption (feeds the run gallery and PDF)."""
from .. import config
from ..style import (COMPARATOR_MAP_FIG_START, FFR_FIG_NUM, MAP_FIG_START, MARKET_SHARE_FIG_NUM, PROC_ORDER,
                     RANKED_FIG_NUM, RATE_TRENDS_FIG_NUM, display_label)

B, E = config.BASE_YEAR, config.END_YEAR

# Code behind each chart ("module:function", plotting function first) and the result tables it draws on.
_CLAIMS = ['loaders.claims:load_detail', 'loaders.claims:aggregate_segments']
_SRC = {
    'decomposition': (['figures.decomposition:plot_figure1', 'analysis.rates:decompose', 'analysis.rates:change_summary',
                       'loaders.claims:national_trend', 'loaders.claims:comparator_trend', 'loaders.claims:load_comparator_detail',
                       *_CLAIMS, 'pipeline:step_figure1'],
                      ['national_volume_rates', 'change_summary']),
    'market_share': (['figures.market_share:plot_figure2', 'analysis.rates:market_share_by_segment',
                      'analysis.rates:national_market_share', *_CLAIMS, 'pipeline:step_figure2'],
                     ['national_market_share']),
    'maps': (['figures.choropleths:plot_state_maps', 'analysis.rates:compute_state_rates', 'analysis.rates:rate_deltas',
              'loaders.enrollment:load_state_ffs', 'loaders.claims:load_detail', 'pipeline:step_state_maps'],
             [f'state_rates_{B}', f'state_rates_{E}', 'state_rate_change']),
    'merged_maps': (['figures.choropleths:plot_merged_state_maps', 'analysis.rates:compute_state_rates', 'analysis.rates:rate_deltas',
                     'loaders.enrollment:load_state_ffs', 'loaders.claims:load_detail', 'pipeline:step_state_maps'],
                    [f'state_rates_{B}', f'state_rates_{E}', 'state_rate_change']),
    'ica_map': (['figures.choropleths:plot_comparator_state_maps', 'figures.choropleths:plot_one_state_map',
                 'analysis.rates:compute_state_rates', 'analysis.rates:rate_deltas', 'loaders.claims:load_comparator_detail',
                 'loaders.enrollment:load_state_ffs', 'pipeline:step_comparator_maps'],
                ['ica_state_rates']),
    'tavr_map': (['figures.choropleths:plot_comparator_state_maps', 'figures.choropleths:plot_one_state_map',
                  'analysis.rates:compute_state_rates', 'analysis.rates:rate_deltas', 'loaders.claims:load_comparator_detail',
                  'loaders.enrollment:load_state_ffs', 'pipeline:step_comparator_maps'],
                 ['tavr_state_rates']),
    'cacs_map': (['figures.choropleths:plot_comparator_state_maps', 'figures.choropleths:plot_one_state_map',
                  'analysis.rates:compute_state_rates', 'analysis.rates:rate_deltas', 'loaders.claims:load_comparator_detail',
                  'loaders.enrollment:load_state_ffs', 'pipeline:step_comparator_maps'],
                 ['cacs_state_rates']),
    'rate_trends': (['figures.rate_trends:plot_rate_trends', 'pipeline:step_rate_trends', 'analysis.rates:decompose',
                     'loaders.claims:load_comparators', 'loaders.claims:load_comparator_detail', 'loaders.claims:comparator_trend',
                     'loaders.claims:national_trend', 'loaders.claims:tavr_cosurgeon_split', 'analysis.rates:services_to_procedures'],
                    ['cta_tavr_cacs_rates', 'tavr_cosurgeon_check', 'national_volume_rates']),
    'ffr_trends': (['figures.rate_trends:plot_ffr_trends', 'figures.rate_trends:plot_rate_trends', 'pipeline:step_rate_trends',
                    'analysis.rates:decompose', 'analysis.rates:services_to_procedures', 'loaders.claims:load_comparators',
                    'loaders.claims:load_comparator_detail', 'loaders.claims:comparator_trend'],
                   ['ffr_rates']),
    'ranked': (['figures.ranked_change:plot_ranked_state_change', 'analysis.rates:state_rate_dispersion',
                'analysis.rates:rate_deltas', 'analysis.rates:compute_state_rates', 'loaders.enrollment:load_state_ffs',
                'loaders.claims:load_detail', 'pipeline:step_state_maps'],
               ['state_rate_change', 'state_rate_dispersion']),
    'change': (['figures.change:plot_change_partial_regression', 'analysis.change:change_frame',
                'analysis.change:fit_change_models', 'analysis.change:partial_regression_frame',
                'analysis.change:change_results_table',
                'loaders.providers:load_workforce_density_frames', 'pipeline:step_workforce_sensitivity'],
               ['workforce_cta_change_by_state', 'workforce_cta_change_models']),
    'panel': (['figures.choropleths:plot_all_modalities_panel', 'analysis.rates:compute_state_rates',
               'loaders.enrollment:load_state_ffs', 'loaders.claims:load_detail', 'pipeline:step_state_maps'],
              [f'state_rates_{E}', f'state_summary_{E}']),
    'density': (['figures.density:plot_density_fit', 'analysis.nb_models:fit_density_models', 'analysis.nb_models:fit_nb_design',
                 'analysis.nb_models:density_partial_curve', 'loaders.providers:load_cta_density_frames',
                 'loaders.demographics:load_gv_demographics', 'pipeline:step_density_models'],
                ['nb_density_models', 'filter_log']),
    'forest': (['figures.forest:plot_forest', 'analysis.tables:specialty_distribution', 'analysis.tables:cta_shares',
                'analysis.nb_models:fit_density_models', 'pipeline:step_table1_forest', 'pipeline:step_density_models'],
               ['nb_density_models', 'table1_specialty_distribution']),
}


def _src(kind):
    """{'sources': [...], 'tables': [...]} for one chart kind."""
    code, tables = _SRC[kind]
    return dict(sources=code, tables=tables)


_MAP_NUMBERS = {proc: MAP_FIG_START + i for i, proc in enumerate(PROC_ORDER)}   # Figures 2–6, same order as choropleths.py
_COMP_MAP_NUMBERS = {label: COMPARATOR_MAP_FIG_START + i for i, label in enumerate(config.COMPARATORS)}   # empty when off
_MAP_RANGE = f'{MAP_FIG_START}–{MAP_FIG_START + len(PROC_ORDER) - 1}'

_COMPARATOR_MAP_FIGURES = {
    config.ICA_LABEL: dict(key='invasive_coronary_angiography', kind='ica_map',
                           title=f'Invasive coronary angiography: state rates {B} / {E} / change',
                           caption='Invasive coronary angiography (diagnostic catheterization with coronary angiography, CPT 93454–93461) '
                                   f'rate per 1,000 FFS beneficiaries by state in {B} and {E}, and the change (red = decrease, '
                                   f'blue = increase). Same layout as Figures {_MAP_RANGE}. Territories excluded.'),
    config.TAVR_LABEL: dict(key='tavr', kind='tavr_map',
                            title=f'TAVR: state rates {B} / {E} / change',
                            caption='Transcatheter aortic valve replacement (CPT 33361–33366) services per 1,000 FFS beneficiaries by state '
                                    f'in {B} and {E}, and the change. TAVR is usually billed by two co-surgeons, so services ≈ 2 × '
                                    f'procedures. States with no {B} rows are grey. Same layout as Figures {_MAP_RANGE}.'),
    config.CACS_LABEL: dict(key='cacs', kind='cacs_map',
                            title=f'Coronary artery calcium score: state rates {B} / {E} / change',
                            caption=f'Coronary artery calcium score (CPT 75571) services per 1,000 FFS beneficiaries by state in {B} and {E}, '
                                    f'and the change. States with no rows in a year (none, or suppressed) are grey. Same layout as Figures {_MAP_RANGE}.'),
}

# Main-text order set by the user 2026-12-17: 1, the modality maps, (comparator maps), ranked CTA change, the CTA/TAVR/CACS
# rate trends, FFR / FFR-CT, and the market-share figure last. Supplement: S1 all-provider density, S2 radiologist, S3
# cardiologist, S4 forest, S5 partial regression, S6 all-modality panel.
FIGURES = [
    dict(stem='figure1_decomposition', label='Figure 1', section='Main text',
         title='Volume vs FFS enrollment vs utilization rate',
         caption='Annual procedure volume, national FFS enrollment and rate per 1,000 beneficiaries '
                 f'for each imaging modality, {B}–{E}. Cardiac MRI includes stress CMR. Resting transthoracic '
                 'echocardiography (CPT 93303–93308) is a context column, not one of the five modalities.'
                 + (' Comparators: invasive coronary angiography (CPT 93454–93461), TAVR (CPT 33361–33366; services ≈ 2 × '
                    'procedures, co-surgeon billing) and coronary artery calcium score (CPT 75571).' if config.COMPARATORS else ''),
         **_src('decomposition')),
    *[dict(stem=f'figure{n}_{proc.lower().replace(" ", "_")}_state_maps', label=f'Figure {n}', section='Main text',
           title=f'{display_label(proc)}: state rates {B} / {E} / change',
           caption=f'{display_label(proc)} rate per 1,000 FFS beneficiaries by state in {B} and {E}, and the change '
                   '(red = decrease, blue = increase). Territories excluded.', **_src('maps'))
      for proc, n in _MAP_NUMBERS.items()],
    dict(stem=f'figure{MAP_FIG_START}_state_maps_all_modalities', label=f'Figure {MAP_FIG_START} (merged)', section='Main text',
         title=f'All five modalities: state rates {B} / {E} / change (Figures {_MAP_RANGE} as one figure)',
         caption=f'Candidate replacement for Figures {_MAP_RANGE}: one row per modality (A–E), columns {B}, {E} and the change '
                 f'({E} minus {B} rate per 1,000 FFS beneficiaries; red = decrease, blue = increase). The two rate maps in a row '
                 'share one purple scale; scales differ between rows. Grey = no base-year rows. Territories excluded.',
         **_src('merged_maps')),
    *[dict(stem=f'figure{n}_{spec["key"]}_state_maps', label=f'Figure {n}', section='Main text',
           title=spec['title'], caption=spec['caption'], **_src(spec['kind']))
      for label, n in _COMP_MAP_NUMBERS.items() for spec in [_COMPARATOR_MAP_FIGURES[label]]],
    dict(stem=f'figure{RANKED_FIG_NUM}_cta_state_ranked_change', label=f'Figure {RANKED_FIG_NUM}', section='Main text',
         title=f'States ranked by change in CTA rate, {B}→{E}',
         caption=f'Each state\'s change in CTA services per 1,000 FFS beneficiaries, {B}→{E}, largest at the top, '
                 f'labelled with the {B} → {E} rates. Dashed line = the median of the 51 absolute differences ({E} minus {B} rate '
                 'per 1,000; each state counts once, so it is not the change in the median rate). Box: median, IQR and '
                 'P90/P10 ratio of the state rates in each year.', **_src('ranked')),
    dict(stem=f'figure{RATE_TRENDS_FIG_NUM}_cta_tavr_cacs_rates', label=f'Figure {RATE_TRENDS_FIG_NUM}', section='Main text',
         title='Cardiac CTA, TAVR, paid calcium-score claims and structural cardiac CT: national rates by year',
         caption=f'National rate per 1,000 FFS beneficiaries by year, {B}–{E}, for cardiac CTA (CPT 75574), TAVR '
                 'procedures (CPT 33361–33366; both heart-team physicians bill the code, so procedures = services ÷ 2, '
                 'checked against the ~49%/49% cardiology/surgery split in tavr_cosurgeon_check), paid claims for a standalone '
                 'coronary artery calcium score (CPT 75571; Medicare has no national coverage policy for calcium scoring, so '
                 'the series reflects claims paid under local contractor policy and excludes self-pay scans) and non-coronary cardiac CT (CPT 75572, the code a TAVR-planning CT '
                 'may be billed under instead of 75574). A calcium score acquired within a CTA is bundled into the CTA '
                 'code, so the CTA and CACS series do not overlap.', **_src('rate_trends')),
    dict(stem=f'figure{FFR_FIG_NUM}_ffr_ffrct_rates', label=f'Figure {FFR_FIG_NUM}', section='Main text',
         title='Invasive FFR and FFR-CT: national rates by year',
         caption=f'National services per 1,000 FFS beneficiaries by year, {B}–{E}, for invasive fractional flow reserve '
                 '(CPT 93571, first vessel; the additional-vessel add-on 93572 is not counted) and FFR-CT (CPT 0501T and '
                 f'0504T through 2023, Category I code 75580 from 2024; the technical-component codes 0502T/0503T are not '
                 'counted). Context for the CTA trend; neither series is part of the five-modality totals. CMS suppresses '
                 'provider–code rows with fewer than 11 beneficiaries, and FFR-CT, the lowest-volume series in the study, '
                 'is the most affected: its rates are a lower bound and should not be read as a headline number.',
         **_src('ffr_trends')),
    dict(stem=f'figure{MARKET_SHARE_FIG_NUM}_market_share', label=f'Figure {MARKET_SHARE_FIG_NUM}', section='Main text',
         title='Relative distribution of the five modalities by setting',
         caption='Each modality\'s share of the combined volume of the five studied modalities in urban/rural × office/facility segments, '
                 'with zoom insets for CTA + CMR + PET.', **_src('market_share')),
    dict(stem='figureS1_nb_all_density', label='Figure S1', section='Supplement',
         title='All-provider density vs CTA rate',
         caption='State CTA rate vs CTA-billing NPIs per 100,000 FFS beneficiaries, with unadjusted and '
                 'age/sex-adjusted negative binomial fits.', **_src('density')),
    dict(stem='figureS2_nb_rad_density', label='Figure S2', section='Supplement',
         title='Radiologist density vs CTA rate',
         caption='Same model as Figure S1, using radiologist NPIs per 100,000 FFS beneficiaries.', **_src('density')),
    dict(stem='figureS3_nb_card_density', label='Figure S3', section='Supplement',
         title='Cardiologist density vs CTA rate',
         caption='Same model as Figure S1, using cardiologist NPIs per 100,000 FFS beneficiaries.', **_src('density')),
    dict(stem='figureS4_density_irr_forest', label='Figure S4', section='Supplement',
         title='Density IRRs before and after adjustment',
         caption='Forest plot of density incidence rate ratios for all providers, radiologists and cardiologists.',
         **_src('forest')),
    dict(stem='figureS5_cta_change_partial_regression', label='Figure S5', section='Supplement',
         title=f'Change in CTA services vs change in radiologist + cardiologist numbers, {B}→{E} (partial regression)',
         caption='Added-variable plot for the count model Δlog CTA = α + β·Δlog physicians + γ·Δlog FFS enrollment: '
                 'each state is plotted after removing the part of both changes explained by its change in FFS '
                 'enrollment, so the slope is the adjusted elasticity β (line through the origin, 95% band from '
                 'HC3 SEs). Radiologists + cardiologists billing any Part B service. The unadjusted Δ rate ~ Δ '
                 'density slopes remain in the model table. Post hoc.', **_src('change')),
    dict(stem=f'figureS6_panel_all_modalities_{E}', label='Figure S6', section='Supplement',
         title=f'All modalities, {E} state rates',
         caption=f'Composite of {E} state rates for all five modalities, one panel per modality, on one colour scale shared by all '
                 'five maps (log10 of the rate per 1,000; tick labels in rates per 1,000), so shades are comparable between modalities.',
         **_src('panel')),
]

SECTIONS = ['Main text', 'Supplement']
