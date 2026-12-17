"""Single source of truth: paths, table names, population rules, HCPCS codes, enrollment, DPI."""
import os
from pathlib import Path

# ==========================================================================
# PATHS & DATABASE — override with environment variables (see .env.example)
# ==========================================================================
REPO_ROOT = Path(__file__).resolve().parents[2]


def load_dotenv(path=None):
    """Read KEY=VALUE lines from the repo's .env into os.environ (never overriding variables already set).

    Each laptop keeps its own .env (gitignored) — scripts/setup_laptop.sh writes the data paths it finds there.
    """
    path = Path(path or REPO_ROOT / '.env')
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.split(' #', 1)[0].strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = (x.strip() for x in line.split('=', 1))
        if value and key not in os.environ:
            os.environ[key] = value.strip('"').strip("'")


load_dotenv()


def _path(env_var, default):
    """Env-var path, resolved against the repo root when relative."""
    p = Path(os.environ.get(env_var) or default).expanduser()
    return p if p.is_absolute() else REPO_ROOT / p


OUTPUT_DIR = _path('CARDIAC_OUTPUT_DIR', 'outputs')   # only for runs made with record=False
LOG_DIR = _path('CARDIAC_LOG_DIR', 'logs')
# One folder per run (figures, tables, console.log, manifest.json, gallery.html, all_figures.pdf).
# Kept outside the iCloud-synced Desktop by default; the repo gets a `runs` link to it.
RUNS_DIR = _path('CARDIAC_RUNS_DIR', Path.home() / 'Downloads' / 'cms_runs')
SAVE_TIFF = os.environ.get('CARDIAC_SAVE_TIFF', '1') != '0'   # submission TIFFs (slow, large)
# Upload each finished run as a GitHub Release on its code-snapshot tag (needs the `gh` CLI, logged in).
PUBLISH_RUNS = os.environ.get('CARDIAC_PUBLISH_RUNS', '1') != '0'
# The results app syncs runs with GitHub (both ways) in the background when it starts.
SYNC_ON_START = os.environ.get('CARDIAC_SYNC_ON_START', '1') != '0'

# Chart discussions (local app): saved on this Mac only; consolidated hypotheses go to docs/hypotheses/.
CONVERSATIONS_DIR = _path('CARDIAC_CONVERSATIONS_DIR', Path.home() / 'Downloads' / 'cms_conversations')
CHAT_BACKEND = os.environ.get('CARDIAC_CHAT_BACKEND', 'auto')   # auto | claude-code | api | handoff
CLAUDE_BIN = os.environ.get('CARDIAC_CLAUDE_BIN', 'claude')      # Claude Code CLI used by the claude-code backend
CHAT_MODEL = os.environ.get('CARDIAC_CHAT_MODEL', 'claude-opus-5-5')
APP_PORT = int(os.environ.get('CARDIAC_APP_PORT', '8765'))

# Raw inputs (read only by scripts/convert_cms_to_parquet.py and scripts/build_database.py)
PARQUET_DIR   = _path('CMS_PARQUET_DIR', Path.home() / 'Downloads' / 'cms_parquet')
REFERENCE_DIR = _path('CMS_REFERENCE_DIR', Path.home() / 'Downloads' / 'Data')   # enrollment .xlsx
GV_PUF_GLOB   = os.path.expanduser(os.environ.get('CMS_GV_GLOB') or str(
    Path.home() / 'Downloads' / 'Medicare_GV_by_National_State_County_2024_copy*.csv'))

# Analysis database: local DuckDB file built from the Parquet files.
# Set CARDIAC_DB=md:<name> (plus MOTHERDUCK_TOKEN) to use a MotherDuck copy instead.
DATABASE = os.path.expanduser(os.environ.get('CARDIAC_DB') or str(PARQUET_DIR / 'cms.duckdb'))

CLAIMS_TABLE     = 'partb_provider_service'  # Physician & Other Practitioners PUF, all years + `year`
ENROLLMENT_TABLE = 'state_ffs_enrollment'    # cleaned (year, state, ffs)
GV_TABLE         = 'gv_puf'                  # Geographic Variation PUF, raw (all VARCHAR)

# ==========================================================================
# STUDY WINDOW
# ==========================================================================
BASE_YEAR = 2018
END_YEAR  = 2024   # 2024 added by the user 2026-11-02 (replaces 2023 as the end year)
GV_YEAR   = 2024
CTA_CODE  = '75574'

# TIFF export settings (JACC: color/grayscale >=300 DPI, line art >=1200 DPI)
TIFF_LINEART_DPI = 1200   # single-panel matplotlib line art
TIFF_PANEL_DPI   = 600    # large multi-panel line art (1200 makes >20k-px files;
                          # raise to 1200 for final submission if files are manageable)
TIFF_RASTER_DPI  = 300    # plotly choropleths (raster)

# ==========================================================================
# ANALYTIC POPULATION & SPECIALTY DEFINITIONS
# 50 states + DC only. Excluded everywhere: American Samoa, Guam, Northern
# Mariana Islands, Puerto Rico, US Virgin Islands, and unknown/invalid codes.
# ==========================================================================
EXCLUDED_AREAS = ('AS', 'GU', 'MP', 'PR', 'VI', 'XX', 'ZZ', '')
EXCL_SQL = f"AND Rndrng_Prvdr_State_Abrvtn NOT IN {EXCLUDED_AREAS}"
TERR = ['AS', 'GU', 'MP', 'PR', 'VI']

RAD_TYPES  = ('Diagnostic Radiology', 'Nuclear Medicine', 'Interventional Radiology')
CARD_TYPES = ('Cardiology', 'Interventional Cardiology',
              'Clinical Cardiac Electrophysiology',
              'Advanced Heart Failure and Transplant Cardiology')

# Modality code sets. Changed by the user 2026-11-04 (ischaemic-testing scope, docs/PENDING.md item 10):
#   Stress Echo  93350 (stress echo, imaging only) + 93351 (stress echo with ECG monitoring). Resting TTE 93306–93308
#                is no longer counted.
#   SPECT MPI    78451 (single study) + 78452 (multiple studies).
#   Cardiac MRI  75557/75561 (morphology + function, without/with contrast) and the stress-perfusion studies
#                75559/75563. 75558/75560/75562/75564 were deleted from CPT in 2010 and have no rows 2018–2024; they
#                are listed because the user's definition names them. The flow-mapping add-on 75565 (a second line
#                on the same study, ~25–31% of the old CMR count) is no longer counted.
#   Cardiac PET  myocardial perfusion PET: 78491/78492 (PET only) + 78430/78431 (PET with concurrent CT, CPT 2020+).
#                Not counted: 78432/78433 (perfusion + metabolic), 78429/78459 (metabolic/viability), 78434 (blood-flow
#                add-on). Set by the user 2026-10-24 (docs/PENDING.md item 1).
STRESS_ECHO_CODES = ('93350', '93351')
SPECT_CODES       = ('78451', '78452')
CMR_CODES         = ('75557', '75558', '75561', '75562')            # morphology + function
STRESS_CMR_CODES  = ('75559', '75560', '75563', '75564')            # with stress imaging (kept inside 'Cardiac MRI')
PET_CODES         = ('78491', '78492', '78430', '78431')
_CMR_ALL = CMR_CODES + STRESS_CMR_CODES

MODALITY_CASE = f"""
    CASE
        WHEN HCPCS_Cd IN {_CMR_ALL}           THEN 'Cardiac MRI'
        WHEN HCPCS_Cd = '{CTA_CODE}'          THEN 'Cardiac CTA'
        WHEN HCPCS_Cd IN {PET_CODES}          THEN 'Cardiac PET'
        WHEN HCPCS_Cd IN {STRESS_ECHO_CODES}  THEN 'Stress Echo'
        WHEN HCPCS_Cd IN {SPECT_CODES}        THEN 'SPECT MPI'
    END
"""

MODALITY_TYPE_CASE = f"""
    CASE
        WHEN HCPCS_Cd IN {_CMR_ALL}           THEN 'Advanced'
        WHEN HCPCS_Cd = '{CTA_CODE}'          THEN 'Advanced'
        WHEN HCPCS_Cd IN {PET_CODES}          THEN 'Advanced'
        WHEN HCPCS_Cd IN {STRESS_ECHO_CODES}  THEN 'Traditional'
        WHEN HCPCS_Cd IN {SPECT_CODES}        THEN 'Traditional'
    END
"""

CARDIAC_HCPCS_WHERE = f"""
    (HCPCS_Cd IN {_CMR_ALL}
     OR HCPCS_Cd = '{CTA_CODE}'
     OR HCPCS_Cd IN {PET_CODES}
     OR HCPCS_Cd IN {STRESS_ECHO_CODES}
     OR HCPCS_Cd IN {SPECT_CODES})
"""

# COMPARATOR PROCEDURES — not imaging modalities: each gets a Figure 1 column and its own state map, and is kept out
# of the modality definitions above so market share, Table 1 and the Traditional/Advanced totals stay imaging-only.
# Invasive coronary angiography (diagnostic catheterization with coronary angiography). Added by the user 2026-10-24.
ICA_LABEL = 'Invasive Coronary Angiography'
ICA_CODES = ('93454', '93455', '93456', '93457', '93458', '93459', '93460', '93461')
# Transcatheter aortic valve replacement, all access routes (33367–33369 bypass add-ons excluded). Added by the user
# 2026-10-24. Usually billed by two co-surgeons (cardiology + cardiac surgery), so services ≈ 2 × procedures.
TAVR_LABEL = 'TAVR'
TAVR_CODES = ('33361', '33362', '33363', '33364', '33365', '33366')
# Coronary artery calcium score (CT, non-contrast). Added by the user 2026-11-02 as a comparator like ICA/TAVR, so
# imaging totals stay unchanged. Medicare often treats it as screening; 12 states have no rows in 2018.
CACS_LABEL = 'CACS'
CACS_CODES = ('75571',)
ALL_COMPARATORS = {ICA_LABEL: ICA_CODES, TAVR_LABEL: TAVR_CODES, CACS_LABEL: CACS_CODES}   # Figure 1 column order
# Switched off by the user 2026-11-04 ("drop TAVR, ICA and CACS for now"): no Figure 1 columns, no comparator maps.
# Flip to True to bring them back unchanged.
INCLUDE_COMPARATORS = os.environ.get('CARDIAC_COMPARATORS', '0') == '1'
COMPARATORS = ALL_COMPARATORS if INCLUDE_COMPARATORS else {}

# FIGURE 1 CONTEXT COLUMN — resting transthoracic echocardiography (TTE). Added by the user 2026-12-17 as a sixth Figure 1
# column (volume, FFS enrollment, rate) so the stress-echo decline can be read against the far larger resting-TTE volume.
# Not an imaging modality of the study: kept out of market share, Table 1, the Traditional/Advanced totals and the maps.
#   93306 (complete TTE with Doppler; ~95% of the volume), 93307 (complete, no Doppler), 93308 (follow-up / limited),
#   93303 / 93304 (congenital, complete / follow-up). 93305 is listed because the user's definition names it; it has no
#   rows 2018–2024.
TTE_LABEL = 'Resting TTE'
TTE_CODES = ('93303', '93304', '93305', '93306', '93307', '93308')
FIG1_CONTEXT = {TTE_LABEL: TTE_CODES}   # the leftmost Figure 1 column(s), before the five modalities

# NATIONAL-RATE CONTEXT SERIES (the CTA/TAVR/CACS and FFR rate-trend figures) — national rates only, never in the imaging totals, Table 1,
# the market-share figure or the comparator maps. Added by the user 2026-11-11.
#   TAVR procedures: CMS requires a heart team, and both the interventional cardiologist and the cardiac surgeon bill
#   the same TAVR code (modifier 62). Cardiology and cardiac/thoracic surgery each bill ~49% of TAVR services in every
#   year 2018–2024 (2024: 48,306 vs 47,862 of 97,814), so Figure 8 plots services ÷ 2 as procedures. The split is
#   written to the `tavr_cosurgeon_check` table of every run.
#   Cardiac structural CT 75572 (cardiac CT with contrast, no coronary CTA): the code a TAVR-planning CT may be billed
#   under instead of 75574, so it is plotted next to CTA and TAVR. 75573 (congenital) is ≤500 services/yr and not plotted.
#   Invasive FFR 93571 (first vessel; the additional-vessel add-on 93572 is not counted). FFR-CT 0501T (complete) and
#   0504T (interpretation) 2018–2023, replaced by the Category I code 75580 from 2024; the technical-component codes
#   0502T/0503T are not counted. Both FFR series follow Cohen et al. (Temporal Trends in Cardiac Testing 2010–2022).
TAVR_SERVICES_PER_PROCEDURE = 2
CARDIAC_CT_LABEL = 'Cardiac structural CT'
CARDIAC_CT_CODES = ('75572',)
FFR_LABEL = 'Invasive FFR'
FFR_CODES = ('93571',)
FFRCT_LABEL = 'FFR-CT'
FFRCT_CODES = ('0501T', '0504T', '75580')
RATE_TREND_PROCS = {TAVR_LABEL: TAVR_CODES, CACS_LABEL: CACS_CODES, CARDIAC_CT_LABEL: CARDIAC_CT_CODES}   # Figure 8, with CTA
FFR_PROCS = {FFR_LABEL: FFR_CODES, FFRCT_LABEL: FFRCT_CODES}                                             # FFR figure (style.FFR_FIG_NUM)
SERVICES_PER_PROCEDURE = {TAVR_LABEL: TAVR_SERVICES_PER_PROCEDURE}   # everything else: 1 service = 1 procedure

# ==========================================================================
# ENROLLMENT: CMS Program Statistics — Original Medicare Enrollment
# National Part A and/or Part B Original Medicare enrollees (person-years, 50 states + DC), 'United States' row of
# table MDCR ENROLL AB 14 (2018, 2024) / AB 2 (2023). State values match KFF's re-publication to the person
# (2018: all 51 states; 2023: NV and SC differ by 1); KFF's 2024 vintage is 0.1% lower in every state.
# ==========================================================================
MEDICARE_ENROLLMENT = {
    2018: 37_994_241, 2019: 37_898_471, 2020: 37_094_414,
    2021: 35_681_342, 2022: 34_596_702, 2023: 33_694_472,
    2024: 33_229_645,
}

# ==========================================================================
# GEOGRAPHY LOOKUPS
# ==========================================================================
STATE_ABBR_MAP = {
    'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR',
    'California': 'CA', 'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE',
    'District of Columbia': 'DC', 'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI',
    'Idaho': 'ID', 'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA',
    'Kansas': 'KS', 'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME',
    'Maryland': 'MD', 'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN',
    'Mississippi': 'MS', 'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE',
    'Nevada': 'NV', 'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM',
    'New York': 'NY', 'North Carolina': 'NC', 'North Dakota': 'ND', 'Ohio': 'OH',
    'Oklahoma': 'OK', 'Oregon': 'OR', 'Pennsylvania': 'PA', 'Rhode Island': 'RI',
    'South Carolina': 'SC', 'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX',
    'Utah': 'UT', 'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA',
    'West Virginia': 'WV', 'Wisconsin': 'WI', 'Wyoming': 'WY',
}

FIPS2ABBR = {'01':'AL','02':'AK','04':'AZ','05':'AR','06':'CA','08':'CO','09':'CT',
             '10':'DE','11':'DC','12':'FL','13':'GA','15':'HI','16':'ID','17':'IL',
             '18':'IN','19':'IA','20':'KS','21':'KY','22':'LA','23':'ME','24':'MD',
             '25':'MA','26':'MI','27':'MN','28':'MS','29':'MO','30':'MT','31':'NE',
             '32':'NV','33':'NH','34':'NJ','35':'NM','36':'NY','37':'NC','38':'ND',
             '39':'OH','40':'OK','41':'OR','42':'PA','44':'RI','45':'SC','46':'SD',
             '47':'TN','48':'TX','49':'UT','50':'VT','51':'VA','53':'WA','54':'WV',
             '55':'WI','56':'WY'}
