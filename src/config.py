"""Family names, brand palette and shared dimensions, in font units."""

FAMILY_NAME = "Pofaki"
FAMILY_NAME_FA = "پفکی"
VERSION_MAJOR = 2
VERSION_MINOR = 0
VERSION = f"{VERSION_MAJOR}.{VERSION_MINOR}"
DESIGNER = "Pofaki Type Lab"

BRAND_FILL = "#E8312A"
BRAND_INK = "#141414"

UPM = 1000
ASCENDER = 880
DESCENDER = -280
LINE_GAP = 60

ALEF_TOP = 670       # ا ل and Latin capitals
X_HEIGHT = 480       # Latin lowercase
TOOTH_TOP = 338      # ب س ن teeth
BAR = 176            # Height of the baseline connection
JOIN_OVERLAP = 3     # Joined letters overlap this much on each side of the seam

SIDE = 24            # Space beside a letter that does not join
CLEAR = 33           # Space between a letter's body and its seam
TOOTH_WIDTH = 146

CONVEX_RADIUS = 54.0   # Every outer corner of a Persian letter
CONCAVE_RADIUS = 14.0  # Every inner corner

DOT_SIZE = 126.0
DOT_BAR_WIDTH = 194.0
DOT_BAR_HEIGHT = 88.0

OUTLINE_RADIUS = 36.0
SHADOW_DX = 42.0
SHADOW_DY = -46.0
SEAM_OVERLAP = 2.5     # Outline and shadow tuck this far under the layer above

BOLD_INSET = 14.0
BOLD_DOT_INSET = 2.5   # Dots stay full so they never shrink to pinpricks
BOLD_TRACKING = 20

# Letters that do not join keep at least this much space, so their outlines
# share one line of ink and never cut into a neighbour.
LETTER_GAP = 46.0
