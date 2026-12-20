"""Core configuration, brand palette, and family metrics for Pofak v1.1."""

from dataclasses import dataclass

FAMILY_NAME = "Pofak"
VERSION = "1.500"
DESIGNER = "Pofak Type Lab"
LICENSE_NAME = "SIL Open Font License 1.1"

# Original Pofak brand palette (Warm Poster Yellow + Vermilion Red + Cream + Jet Ink)
BRAND_FILL = "#E8312A"      # Vermilion Red (punchy comic ink fill)
BRAND_ACCENT = "#141414"    # Jet Ink
BRAND_BG = "#FFD93D"        # Warm Butter/Poster Yellow
BRAND_CARD = "#FFF9EB"      # Warm Paper Cream
BRAND_INK = "#141414"       # Deep Comic Charcoal Ink

# Master UPM & Vertical Metrics (1000 UPM standard)
UPM = 1000
ASCENDER = 880
DESCENDER = -280
LINE_GAP = 60

# Readability-tuned Persian anatomical coordinates (strict typographic grid)
BASELINE = 0
JOIN_BOT = 0
JOIN_TOP = 176      # Crisp sleek connecting baseline bar
JOIN_OVERLAP = 3    # Tight 3u bilateral overlap -> 6u seamless fusion, ZERO bleed outside Outline!

ALEF_TOP = 670      # Cap / Alef height (matched by Latin A-Z)
X_HEIGHT = 480      # Chunky friendly Latin lowercase x-height
TOOTH_TOP = 340     # Exact harmonized tooth peak (ب پ ت ث ن ی س ش)
HEAD_TOP = 432      # Harmonized head height (ف ق و ه م ع ص ض ح ج خ)
BOWL_BOT = -115     # Harmonized deep bowl descender (ن س ش ص ض ق ل ی)
TAIL_BOT = -155     # Sweeping descender (ر ز ژ و م)

# Layer generation parameters (in font units)
OUTLINE_RADIUS = 36.0       # Sleek, crisp comic ink outline (zero blobby crowding!)
SHADOW_DX = 42.0            # Offset 3D shadow X shift (right)
SHADOW_DY = -46.0           # Offset 3D shadow Y shift (down)
SHADOW_STEPS = 10           # Ultra-smooth extrusion steps

# Companion Lighter Display weight ("Pofak Bold") optical slimming
BOLD_ERODE_RADIUS = 14.0     # Gentle optical slimming on main bodies (dots stay plump!)
BOLD_DOT_ERODE_RADIUS = 2.5 # Preserves dot fullness so dots never shrink to pinpricks
BOLD_EXTRA_TRACKING = 20    # Subtle breathing room on non-connecting glyphs in Bold cut

# Crisp sculpted internal slit-counter thickness
SLIT_WIDTH = 28.0

# Tight, readable dot geometry
DOT_DIAMOND_SIZE = 126.0
DOT_BAR_WIDTH = 194.0
DOT_BAR_HEIGHT = 84.0
DOT_GAP = 34.0


@dataclass(frozen=True)
class FontVariant:
    family_name: str
    style_name: str
    file_slug: str
    weight_class: int
    description: str


VARIANTS = [
    FontVariant(FAMILY_NAME, "Black", f"{FAMILY_NAME}-Black", 900, "Ultra-heavy comic display fill"),
    FontVariant(FAMILY_NAME, "Bold", f"{FAMILY_NAME}-Bold", 700, "Readable roomier text/caption companion weight"),
    FontVariant(f"{FAMILY_NAME} Outline", "Regular", f"{FAMILY_NAME}-Outline", 900, "Uniform comic ink outline backplate"),
    FontVariant(f"{FAMILY_NAME} Shadow", "Regular", f"{FAMILY_NAME}-Shadow", 900, "Offset 3D comic drop shadow"),
]
