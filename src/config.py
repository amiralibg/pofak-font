"""Core configuration, brand palette, and family metrics for Pofak v1.1."""

from dataclasses import dataclass

FAMILY_NAME = "Pofak"
VERSION = "1.100"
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

# Readability-tuned Persian anatomical coordinates
BASELINE = 0
JOIN_BOT = 0
JOIN_TOP = 184
JOIN_OVERLAP = 44

ALEF_TOP = 675      # Cap / Alef height (matched by Latin A-Z)
X_HEIGHT = 480      # Chunky friendly Latin lowercase x-height
TOOTH_TOP = 338     # Clear, unmistakable tooth peak
HEAD_TOP = 448      # Plump head height (ف ق و ه م ع)
BOWL_BOT = -125     # Deep bowl descender (ن س ش ص ض ق ل ی)
TAIL_BOT = -165     # Sweeping descender (ر ز ژ و م)

# Layer generation parameters (in font units)
OUTLINE_RADIUS = 42.0       # Clean uniform comic ink outline behind Fill
SHADOW_DX = 46.0            # Offset 3D shadow X shift (right)
SHADOW_DY = -52.0           # Offset 3D shadow Y shift (down)
SHADOW_STEPS = 8            # Smooth extrusion steps (starts offset so Outline is independent)

# Companion Body/Text weight ("Pofak Bold") optical erosion
BOLD_ERODE_RADIUS = 13.0    # Slims stems by ~26u & widens every counter by +26u for body readability!
BOLD_EXTRA_TRACKING = 24    # Extra breathing room on non-connecting glyphs in Bold text cut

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
