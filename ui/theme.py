import flet as ft

# Map lowercase colors/icons to uppercase Colors/Icons for backward compatibility with Flet 0.85.2
ft.colors = ft.Colors
ft.icons = ft.Icons

# Map ft.Icon name keyword to icon for Flet version compatibility
_original_icon_init = ft.Icon.__init__
def _new_icon_init(self, *args, **kwargs):
    if "name" in kwargs:
        kwargs["icon"] = kwargs.pop("name")
    _original_icon_init(self, *args, **kwargs)
ft.Icon.__init__ = _new_icon_init

# Map ft.Container clickable keyword for Flet version compatibility
_original_container_init = ft.Container.__init__
def _new_container_init(self, *args, **kwargs):
    if "clickable" in kwargs:
        kwargs.pop("clickable")
    _original_container_init(self, *args, **kwargs)
ft.Container.__init__ = _new_container_init

# Map border.all helper for Flet version compatibility
if not hasattr(ft.border, "all"):
    def _border_all(width: float = 1, color: str = "#FFFFFF"):
        side = ft.border.BorderSide(width, color)
        return ft.border.Border(side, side, side, side)
    ft.border.all = _border_all

# Map padding helpers for Flet version compatibility
if not hasattr(ft.padding, "all") or not hasattr(ft.padding, "only"):
    class PaddingHelper:
        def all(self, val):
            return ft.Padding(val, val, val, val)
        def symmetric(self, horizontal=0, vertical=0):
            return ft.Padding(horizontal, vertical, horizontal, vertical)
        def only(self, left=0, top=0, right=0, bottom=0):
            return ft.Padding(left, top, right, bottom)
    ft.padding = PaddingHelper()

# Map margin helpers for Flet version compatibility
if not hasattr(ft.margin, "all") or not hasattr(ft.margin, "only"):
    class MarginHelper:
        def all(self, val):
            return ft.Margin(val, val, val, val)
        def symmetric(self, horizontal=0, vertical=0):
            return ft.Margin(horizontal, vertical, horizontal, vertical)
        def only(self, left=0, top=0, right=0, bottom=0):
            return ft.Margin(left, top, right, bottom)
    ft.margin = MarginHelper()

# ---------------------------------------------------------
# Premium Color Tokens - Neo Teal (Linear/Raycast/Cursor feel)
# ---------------------------------------------------------
COLOR_BG = "#050A0E"              # Dark slate space background
COLOR_SURFACE = "#0F1720"         # Premium dark gray surface
COLOR_SURFACE_LIGHT = "#141F29"   # Card background
COLOR_BORDER_MUTED = "rgba(255,255,255,0.06)" # Fine border line color
COLOR_BORDER_GLOW = "rgba(0,229,255,0.12)"   # Teal glow border

COLOR_ACCENT_INDIGO = "#00E5FF"    # Neo Teal primary
COLOR_ACCENT_VIOLET = "#4FF2FF"    # Accent Hover
COLOR_ACCENT_CYAN = "#00E5FF"      # Accent Highlight
COLOR_ACCENT_GREEN = "#10B981"     # Success
COLOR_ACCENT_RED = "#EF4444"       # Error
COLOR_ACCENT_WARNING = "#F59E0B"   # Warning

COLOR_TEXT_PRIMARY = "#ECFEFF"     # Premium icy white main body
COLOR_TEXT_SECONDARY = "#8FA2B7"   # Muted blue-gray secondary text
COLOR_TEXT_MUTED = "#5A728E"       # Subtle tertiary text
COLOR_TEXT_GLOW = "#00E5FF"        # Neo Teal glowing label

# Backward compatibility map
COLOR_BORDER_BASE = COLOR_BORDER_MUTED
COLOR_ACCENT_CYAN_LIGHT = COLOR_ACCENT_VIOLET
COLOR_ACCENT_TEAL = COLOR_ACCENT_CYAN

GRADIENT_BTN_PRIMARY = ft.LinearGradient(colors=[COLOR_ACCENT_INDIGO, COLOR_ACCENT_VIOLET])
GRADIENT_BTN_SECONDARY = ft.LinearGradient(colors=[COLOR_SURFACE_LIGHT, COLOR_SURFACE_LIGHT])

# Version-agnostic alignment constants for Flet compatibility
ALIGN_TOP_LEFT = ft.alignment.Alignment(-1.0, -1.0)
ALIGN_BOTTOM_RIGHT = ft.alignment.Alignment(1.0, 1.0)
ALIGN_CENTER = ft.alignment.Alignment(0.0, 0.0)

# ---------------------------------------------------------
# Soft Shadows (No harsh glows)
# ---------------------------------------------------------
SHADOW_GLASS = ft.BoxShadow(
    spread_radius=0,
    blur_radius=8,
    color="rgba(0, 0, 0, 0.3)",
    offset=ft.Offset(0, 4)
)

def get_glow_shadow(color: str = COLOR_ACCENT_INDIGO, opacity: float = 0.08) -> ft.BoxShadow:
    """Returns a premium soft shadow without neon overload."""
    return ft.BoxShadow(
        spread_radius=0,
        blur_radius=12,
        color=ft.colors.with_opacity(opacity, color),
        offset=ft.Offset(0, 2)
    )

# ---------------------------------------------------------
# Animation Profiles (Strictly 180ms as requested)
# ---------------------------------------------------------
ANIM_SMOOTH = ft.Animation(180, ft.AnimationCurve.DECELERATE)
ANIM_FAST = ft.Animation(120, ft.AnimationCurve.EASE_OUT)

# ---------------------------------------------------------
# Container Style Helper
# ---------------------------------------------------------
def glass_container_style(border_color: str = COLOR_BORDER_MUTED, has_glow: bool = False, glow_color: str = COLOR_ACCENT_INDIGO) -> dict:
    """Style sheet dictionary for clean, non-glass premium borders and cards (18px radius)."""
    shadows = [SHADOW_GLASS]
    if has_glow:
        shadows.append(get_glow_shadow(glow_color))
        
    return {
        "bgcolor": COLOR_SURFACE_LIGHT,
        "border": ft.border.all(1, border_color),
        "border_radius": 18,
        "shadow": shadows,
        "animate": ANIM_SMOOTH
    }

# ---------------------------------------------------------
# Spacing & Margin Compatibility Helpers
# ---------------------------------------------------------
def padding_all(val: float) -> ft.Padding:
    """Version-safe padding on all sides."""
    return ft.Padding(val, val, val, val)

def padding_symmetric(horizontal: float = 0, vertical: float = 0) -> ft.Padding:
    """Version-safe symmetric padding."""
    return ft.Padding(horizontal, vertical, horizontal, vertical)

def margin_only(left: float = 0, top: float = 0, right: float = 0, bottom: float = 0) -> ft.Margin:
    """Version-safe margin constraints."""
    return ft.Margin(left, top, right, bottom)

def safe_update(control):
    """Safely updates a Flet control only if it is currently attached to a page."""
    if not control:
        return
    try:
        if control.page:
            control.update()
    except (RuntimeError, AssertionError):
        pass

