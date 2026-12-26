"""Publication typography (JACC: optimal 12 pt, min 10 pt) and the shared color palette."""
import matplotlib.pyplot as plt

from . import config


def apply_rcparams():
    """Set matplotlib defaults used by every figure."""
    plt.rcParams['figure.dpi'] = 150
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.size'] = 12          # base lettering 12 pt
    plt.rcParams['axes.titlesize'] = 13
    plt.rcParams['axes.labelsize'] = 12
    plt.rcParams['xtick.labelsize'] = 10    # never below 10 pt
    plt.rcParams['ytick.labelsize'] = 10
    plt.rcParams['legend.fontsize'] = 10


COLOR_ECHO  = '#7B8FA1'
COLOR_SPECT = '#A8BED1'
COLOR_CTA   = '#8B3A8B'
COLOR_MRI   = '#C154C1'
COLOR_PET   = '#E88BE8'

PROC_ORDER  = ['Stress Echo', 'SPECT MPI', 'Cardiac CTA', 'Cardiac MRI', 'Cardiac PET']
PROC_COLORS = [COLOR_ECHO, COLOR_SPECT, COLOR_CTA, COLOR_MRI, COLOR_PET]
# Legend / title text where it differs from the category key.
DISPLAY_LABELS = {'Cardiac MRI': 'Cardiac MRI (stress CMR included)'}
# Figure 1 adds the comparator procedures (config.COMPARATORS, empty when switched off) after the imaging modalities.
FIG1_ORDER  = list(config.FIG1_CONTEXT) + PROC_ORDER + list(config.COMPARATORS)   # resting TTE first (user 2026-12-17), five modalities, comparators
# Figure numbers (order set by the user 2026-12-17; the five modality maps merged into one Figure 2 on 2026-12-26 for the
# journal's 8-display-item limit): 1 volume / enrollment / rate; 2 the state maps of all five modalities (one row each);
# comparator maps (only when switched on) right after it; then the states ranked by Δ CTA, the CTA / TAVR / CACS rate
# trends, the invasive-FFR / FFR-CT rates, and last the market-share figure. Supplement: S1 all-provider density,
# S2 radiologist density, S3 cardiologist density, S4 forest plot, S5 partial regression, S6 all-modality state panel.
MAP_FIG_NUM = 2
COMPARATOR_MAP_FIG_START = MAP_FIG_NUM + 1                              # 3, used only when the comparators are on
RANKED_FIG_NUM = COMPARATOR_MAP_FIG_START + len(config.COMPARATORS)    # 3 (6 with the three comparator maps)
RATE_TRENDS_FIG_NUM = RANKED_FIG_NUM + 1                                # 4: CTA, TAVR, CACS, structural CT
FFR_FIG_NUM = RATE_TRENDS_FIG_NUM + 1                                   # 5: invasive FFR / FFR-CT
MARKET_SHARE_FIG_NUM = FFR_FIG_NUM + 1                                  # 6: modality share by setting (last)


def display_label(proc):
    """Legend/title text for a modality key (e.g. 'Cardiac MRI' → 'Cardiac MRI (stress CMR included)')."""
    return DISPLAY_LABELS.get(proc, proc)

COLOR_VOLUME     = '#C0392B'
COLOR_ENROLLMENT = '#7F8C8D'
COLOR_RATE       = '#2471A3'

# Density-model figures (8, 9, S1, S2)
BLUE, PURPLE, GRAY, CARD_RED = '#2166ac', '#8B3A8B', '#888780', '#C0392B'

# Figure S6 (one scale shared by all modalities, log10) uses greens so it is not read on the per-row purple scale of Figure 2.
GREEN_SCALE = [
    [0.0,  '#f0f7ec'], [0.15, '#d3ebc6'], [0.3,  '#aedba0'],
    [0.45, '#7fc77c'], [0.6,  '#4daf5b'], [0.75, '#238b45'],
    [0.9,  '#116b34'], [1.0,  '#00441b'],
]
PURPLE_SCALE = [
    [0.0,  '#f2e6f7'], [0.15, '#e0c7ee'], [0.3,  '#cc9edf'],
    [0.45, '#b676d0'], [0.6,  '#9b4dba'], [0.75, '#7e2ea0'],
    [0.9,  '#5e1580'], [1.0,  '#3b0062'],
]
DELTA_SCALE = [
    [0.0,  '#b2182b'], [0.25, '#ef8a62'], [0.5,  '#f7f7f7'],
    [0.75, '#67a9cf'], [1.0,  '#2166ac'],
]

CHORO_FONT = dict(size=14)   # plotly px sizes; 14 px ≈ 10.5 pt at export scale
