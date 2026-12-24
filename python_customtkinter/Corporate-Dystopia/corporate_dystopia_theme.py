"""
Corporate Dystopia theme for CustomTkinter  —  v0.4
===================================================
Do not edit per app. Apps import from here so every tool shares one look.
Colors are (light, dark) tuples; CustomTkinter switches them with appearance mode.
"""

from __future__ import annotations

import tkinter
import tkinter.font as tkfont
from pathlib import Path
from typing import Callable

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk

ICON_DIR = Path(__file__).resolve().parent / "assets" / "icons"

# =============================================================================
# COLOR TOKENS
# =============================================================================
C = {
    # backgrounds
    "canvas":         ("#F0F1F2", "#131414"),   # window bg
    "base":           ("#FFFFFF", "#1B1E1F"),   # cards, side nav, inputs
    "header":         ("#232323", "#222526"),   # top header bar
    "stripe":         ("#F8F8F9", "#282B2D"),   # zebra rows, flattened
    # text
    "text":           ("#1B1E1F", "#FFFFFF"),
    "text_weak":      ("#4C5356", "#DFE2E6"),
    "text_weaker":    ("#636A6D", "#A8ADB3"),   # labels, meta
    "text_weakest":   ("#A8ADB3", "#7A8084"),   # placeholders
    "text_inverse":   ("#FFFFFF", "#FFFFFF"),   # on header / filled buttons
    "text_inverse_weak": ("#D2D2D2", "#CCCCCC"),  # 80% white, flattened
    # lines
    "line":           ("#DFE2E6", "#34393B"),   # dividers, card borders
    "line_strong":    ("#636A6D", "#A8ADB3"),   # input borders
    "line_inverse":   ("#383838", "#3A3D3E"),   # divider/hover on header
    # primary action (blue)
    "primary":        ("#003C80", "#6E9CD0"),
    "primary_hover":  ("#002D60", "#318CF3"),
    "primary_pressed":("#002249", "#2C84EA"),
    "primary_subtle": ("#EDF1F6", "#253242"),   # flattened
    "disabled":       ("#A8ADB3", "#7A8084"),
    "quiet_hover":    ("#F2F2F2", "#2A2D2E"),   # flattened
    # feedback  (basic = text/icon/fill, weak = soft background for tags/banners)
    "success":        ("#0A7A2D", "#42B85A"),
    "success_weak":   ("#DBF0DE", "#233A27"),
    "warning":        ("#B75E00", "#FDB453"),
    "warning_weak":   ("#F9E6CB", "#433A2B"),
    "danger":         ("#D01628", "#F2595A"),
    "danger_hover":   ("#B50116", "#F03D3E"),
    "danger_weak":    ("#FFDBDB", "#432627"),
    "info":           ("#1477BD", "#489EDB"),
    "info_weak":      ("#CCE6F9", "#21323E"),
}

# =============================================================================
# PALETTE  — fixed values, same in light & dark.
# UI chrome uses C[...] above; use PALETTE for charts, illustrations, highlights.
# The first two rows are a gray ramp and a blue ramp.
# Buttons and links use C["primary"], not PALETTE.
# =============================================================================
PALETTE = {
    # neutrals (gray)
    "eerie_black":     "#232323",
    "mine_shaft":      "#383838",
    "boulder":         "#797979",
    "quick_silver":    "#A6A6A6",
    "alto":            "#D2D2D2",
    "mercury":         "#E8E8E8",
    # blue ramp
    "congress_blue":   "#00418C",
    "azure":           "#3367A3",
    "cerulean_frost":  "#668DBA",
    "polo_blue":       "#99B3D1",
    "periwinkle":      "#CCD9E8",
    "catskill_white":  "#E5ECF3",
    # accents
    "terracotta":      "#E67364",
    "yellow_orange":   "#FAAA3B",
    "corvette":        "#FAD2AA",
    "cornflower":      "#8CBDE6",
    "viola":           "#C882BE",
    "soap":            "#DCCDF0",
    # signal colors — for UI feedback prefer C["danger"/"warning"/"success"]
    "monza":           "#DA0B1E",
    "lightning_yellow": "#FCCD22",
    "apple":           "#63A844",
    "lime":            "#C1FE06",
}

# Categorical order for charts/series (distinct hues first, then tints).
CHART_SERIES = [PALETTE[k] for k in (
    "congress_blue", "yellow_orange", "cornflower", "terracotta", "viola",
    "boulder", "cerulean_frost", "apple", "corvette", "soap",
)]

# =============================================================================
# SPACING / SHAPE
# =============================================================================
SP = {  # use these names in code: SP[400] == 16
    50: 2, 100: 4, 150: 6, 200: 8, 300: 12, 400: 16, 500: 20, 600: 24, 700: 28, 800: 32,
    1000: 40, 1200: 48, 1600: 64,
}
RADIUS_S = 4        # checkbox, tag corners
RADIUS_M = 8        # cards, dialogs, inputs
HEIGHT = 36         # standard control height
PILL = HEIGHT // 2  # buttons are pills

HEADER_HEIGHT = 64
SIDE_NAV_WIDTH = 260
SIDE_NAV_ITEM_HEIGHT = 52

# =============================================================================
# TYPOGRAPHY  — Verdana (Windows, macOS), falling back to its Linux look-alike DejaVu Sans
# =============================================================================
_FONT_FALLBACKS = ("Verdana", "DejaVu Sans")
_family_cache: dict[str, str] = {}

TYPE = {   # name: (size_px, weight)
    "h1":     (28, "bold"),     # page headline
    "h2":     (20, "bold"),     # section headline inside a card
    "h3":     (16, "bold"),     # card title / dialog title
    "body":   (14, "normal"),
    "body_b": (14, "bold"),
    "label":  (12, "bold"),     # field labels (above inputs)
    "small":  (12, "normal"),   # meta, status, table header
    "product": (18, "bold"),    # product name in header
}


def _pick(candidates: tuple[str, ...], key: str) -> str:
    if key not in _family_cache:
        installed = set(tkfont.families())
        _family_cache[key] = next((f for f in candidates if f in installed), candidates[-1])
    return _family_cache[key]


def font(kind: str = "body") -> ctk.CTkFont:
    size, weight = TYPE[kind]
    return ctk.CTkFont(family=_pick(_FONT_FALLBACKS, "text"), size=size, weight=weight)


# =============================================================================
# ICONS  — Lucide PNG masks (assets/icons, white, 96x96, stroke 1.25) tinted per theme
# To add one: take the SVG from lucide.dev, set stroke-width="1.25", render a 96x96 white PNG.
# =============================================================================
ICON = {   # name used in code: Lucide file name
    "home": "house", "list": "list", "edit": "square-pen", "table": "table",
    "settings": "settings", "clock": "clock", "bell": "bell", "help": "circle-help",
    "search": "search", "add": "plus", "delete": "trash-2", "calendar": "calendar",
    "chevron_down": "chevron-down", "chevron_up": "chevron-up", "theme": "sun-moon",
    "people": "users", "rocket": "rocket", "check": "check", "info": "info",
    "warning": "triangle-alert", "close": "x", "chart": "chart-column",
    "document": "file-text", "filter": "funnel", "refresh": "refresh-cw",
}
_mask_cache: dict[str, Image.Image] = {}


def _tint(name: str, color: str) -> Image.Image:
    if name not in _mask_cache:
        _mask_cache[name] = Image.open(ICON_DIR / f"{name}.png").convert("RGBA").getchannel("A")
    img = Image.new("RGBA", _mask_cache[name].size, color)
    img.putalpha(_mask_cache[name])
    return img


def icon(name: str, color: str | tuple[str, str] = C["text"], size: int = 18) -> ctk.CTkImage:
    """Icon (an ICON value, e.g. ICON["home"]) in a (light, dark) color pair; follows the theme."""
    light, dark = (color, color) if isinstance(color, str) else color
    return ctk.CTkImage(light_image=_tint(name, light), dark_image=_tint(name, dark), size=(size, size))


def setup(mode: str = "light"):
    """Call once before creating the App."""
    ctk.set_appearance_mode(mode)
    ctk.set_default_color_theme("blue")   # base; every widget below overrides colors


# =============================================================================
# BUTTONS  — pill shaped
# =============================================================================
def _button(master, text, command, variant, width, icon_name=None, **kw):
    styles = {
        "primary":   dict(fg_color=C["primary"], hover_color=C["primary_hover"],
                          text_color=C["text_inverse"], border_width=0),
        "secondary": dict(fg_color="transparent", hover_color=C["primary_subtle"],
                          text_color=C["primary"], border_width=2, border_color=C["primary"]),
        "tertiary":  dict(fg_color="transparent", hover_color=C["primary_subtle"],
                          text_color=C["primary"], border_width=0),
        "danger":    dict(fg_color=C["danger"], hover_color=C["danger_hover"],
                          text_color=C["text_inverse"], border_width=0),
    }
    if icon_name:
        kw["image"] = icon(icon_name, styles[variant]["text_color"], 16)
    height = kw.pop("height", HEIGHT)
    return ctk.CTkButton(master, text=text, command=command, width=width, height=height,
                         corner_radius=height // 2,
                         font=font("body_b" if variant != "tertiary" else "body"),
                         text_color_disabled=C["disabled"], **{**styles[variant], **kw})


def primary_button(master, text, command=None, width=120, **kw):
    """Main action. One per area, placed on the right."""
    return _button(master, text, command, "primary", width, **kw)


def secondary_button(master, text, command=None, width=110, **kw):
    """Cancel / Clear / Back: outlined primary."""
    return _button(master, text, command, "secondary", width, **kw)


def tertiary_button(master, text, command=None, width=90, **kw):
    """Text-only primary button for low-emphasis actions (row actions, links)."""
    return _button(master, text, command, "tertiary", width, **kw)


def danger_button(master, text, command=None, width=120, **kw):
    """Destructive confirm only (inside ConfirmDialog)."""
    return _button(master, text, command, "danger", width, **kw)


def icon_button(master, name: str, command=None, on_header=False, size=18, **kw):
    """Round icon-only button (name = an ICON value). on_header=True for the dark header bar."""
    return ctk.CTkButton(master, text="", image=icon(name, C["text_inverse"] if on_header else C["text"], size),
                         command=command, width=HEIGHT, height=HEIGHT, corner_radius=PILL,
                         fg_color="transparent",
                         hover_color=C["line_inverse"] if on_header else C["quiet_hover"], **kw)


# =============================================================================
# FORM CONTROLS  — white field, 1px grey border, primary on focus
# =============================================================================
def _focus_border(widget, target=None):
    target = target or widget
    widget.bind("<FocusIn>", lambda _e: target.configure(border_color=C["primary"]), add="+")
    widget.bind("<FocusOut>", lambda _e: target.configure(border_color=C["line_strong"]), add="+")


def field_label(master, text: str, required: bool = False):
    """Bold label above an input. required=True adds a red asterisk."""
    if not required:
        return ctk.CTkLabel(master, text=text, font=font("label"), text_color=C["text"], anchor="w")
    box = ctk.CTkFrame(master, fg_color="transparent")
    ctk.CTkLabel(box, text=text, font=font("label"), text_color=C["text"]).pack(side="left")
    ctk.CTkLabel(box, text=" *", font=font("label"), text_color=C["danger"]).pack(side="left")
    return box


def entry(master, placeholder: str = "", width: int = 200, **kw) -> ctk.CTkEntry:
    e = ctk.CTkEntry(master, placeholder_text=placeholder, width=width, height=HEIGHT,
                     corner_radius=RADIUS_S, border_width=1, font=font("body"),
                     fg_color=C["base"], border_color=C["line_strong"], text_color=C["text"],
                     placeholder_text_color=C["text_weakest"], **kw)
    _focus_border(e)
    return e


def textarea(master, height: int = 100, **kw) -> ctk.CTkTextbox:
    t = ctk.CTkTextbox(master, height=height, corner_radius=RADIUS_S, border_width=1,
                       font=font("body"), fg_color=C["base"], border_color=C["line_strong"],
                       text_color=C["text"], wrap="word", **kw)
    _focus_border(t._textbox, t)
    return t


class Select(ctk.CTkFrame):
    """Dropdown: bordered field, thin primary chevron, themed popup list.
    Built from scratch because CTkComboBox's drawn arrow and right border can't be restyled.
    API: .get() / .set(value) / .configure_values(list); command(value) fires on pick.
    Keyboard: Space/Enter/Down opens; Up/Down moves; Enter picks; Escape closes.
    """

    def __init__(self, master, values: list[str], width: int = 200, command=None,
                 placeholder: str = ""):
        super().__init__(master, width=width, height=HEIGHT, corner_radius=RADIUS_S, border_width=1,
                         fg_color=C["base"], border_color=C["line_strong"], cursor="hand2")
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._values = list(values)
        self._command = command
        self._placeholder = placeholder
        self._value = ""
        self._popup = None
        self._label = ctk.CTkLabel(self, text="", font=font("body"), anchor="w", text_color=C["text"])
        self._label.grid(row=0, column=0, sticky="ew", padx=(SP[300], 0), pady=2)
        self._chev_down = icon(ICON["chevron_down"], C["primary"], 16)
        self._chev_up = icon(ICON["chevron_up"], C["primary"], 16)
        self._chev = ctk.CTkLabel(self, text="", image=self._chev_down, width=20)
        self._chev.grid(row=0, column=1, padx=(SP[200], SP[300]), pady=2)
        for w in (self, self._label, self._chev):
            w.bind("<Button-1>", lambda _e: self.toggle())
            w.bind("<Enter>", lambda _e: self._hover(True))
            w.bind("<Leave>", lambda _e: self._hover(False))
        tkinter.Frame.configure(self, takefocus=True)   # Tab key reaches the field
        for key in ("<space>", "<Return>", "<Down>"):
            self.bind(key, lambda _e: self.open())
        self.set(self._values[0] if self._values and not placeholder else "")

    # --- public API ---------------------------------------------------------
    def get(self) -> str:
        return self._value

    def set(self, value: str):
        self._value = value
        if value:
            self._label.configure(text=value, text_color=C["text"])
        else:
            self._label.configure(text=self._placeholder, text_color=C["text_weakest"])

    def configure_values(self, values: list[str]):
        self._values = list(values)

    # --- popup --------------------------------------------------------------
    def _hover(self, on: bool):
        if self.cget("border_color") != C["danger"] and not self._popup:
            self.configure(border_color=C["text"] if on else C["line_strong"])

    def toggle(self):
        self.close() if self._popup else self.open()

    def open(self):
        if self._popup or not self._values:
            return
        self.focus_set()
        self.configure(border_color=C["primary"])
        self._chev.configure(image=self._chev_up)
        top = ctk.CTkToplevel(self)
        top.overrideredirect(True)
        top.configure(fg_color=C["line_strong"])
        top.attributes("-topmost", True)
        box = ctk.CTkFrame(top, corner_radius=0, fg_color=C["base"])
        box.pack(fill="both", expand=True, padx=1, pady=1)
        rows = min(len(self._values), 8)
        scale = ctk.ScalingTracker.get_widget_scaling(self)
        item_h = HEIGHT
        holder = (ctk.CTkScrollableFrame(box, fg_color=C["base"], height=rows * item_h,
                                         scrollbar_button_color=C["line"], corner_radius=0)
                  if len(self._values) > rows else box)
        if holder is not box:
            holder.pack(fill="both", expand=True)
        self._items = []
        for v in self._values:
            on = v == self._value
            b = ctk.CTkButton(holder, text=v, anchor="w", height=item_h, corner_radius=0,
                              border_spacing=SP[300] - 2,
                              font=font("body_b" if on else "body"),
                              fg_color=C["primary_subtle"] if on else C["base"],
                              hover_color=C["primary_subtle"],
                              text_color=C["primary"] if on else C["text"],
                              command=lambda val=v: self._pick(val))
            b.pack(fill="x")
            self._items.append(b)
        self._cursor = self._values.index(self._value) if self._value in self._values else -1
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height() + 2
        w = self.winfo_width()
        top.update_idletasks()
        h = (box.winfo_reqheight() + 2) if holder is box else int((rows * item_h + 2) * scale)
        if y + h > self.winfo_screenheight():           # flip above when near screen bottom
            y = self.winfo_rooty() - h - 2
        top.geometry(f"{w}x{h}+{x}+{y}")
        self._popup = top
        top.bind("<Escape>", lambda _e: self.close())
        top.bind("<Return>", lambda _e: self._cursor >= 0 and self._pick(self._values[self._cursor]))
        top.bind("<Up>", lambda _e: self._move(-1))
        top.bind("<Down>", lambda _e: self._move(1))
        top.bind("<Button-1>", self._click_outside, add="+")
        top.after(10, lambda: (top.focus_force(), top.grab_set()))

    def _move(self, step: int):
        if not self._items:
            return
        self._cursor = max(0, min(len(self._items) - 1, self._cursor + step))
        for i, b in enumerate(self._items):
            b.configure(fg_color=C["primary_subtle"] if i == self._cursor else C["base"])

    def _click_outside(self, e):
        p = self._popup
        if p and not (p.winfo_rootx() <= e.x_root < p.winfo_rootx() + p.winfo_width()
                      and p.winfo_rooty() <= e.y_root < p.winfo_rooty() + p.winfo_height()):
            self.close()

    def _pick(self, value: str):
        self.set(value)
        self.close()
        if self._command:
            self._command(value)

    def close(self):
        if self._popup:
            try:
                self._popup.grab_release()
            except Exception:
                pass
            self._popup.destroy()
            self._popup = None
        self._chev.configure(image=self._chev_down)
        if self.cget("border_color") != C["danger"]:
            self.configure(border_color=C["line_strong"])
        self.focus_set()


def select(master, values: list[str], width: int = 200, command=None, placeholder: str = "") -> Select:
    return Select(master, values, width, command, placeholder)


def checkbox(master, text: str, checked: bool = False, **kw) -> ctk.CTkCheckBox:
    cb = ctk.CTkCheckBox(master, text=text, font=font("body"), text_color=C["text"],
                         checkbox_width=20, checkbox_height=20, corner_radius=RADIUS_S - 2,
                         border_width=1, border_color=C["line_strong"], fg_color=C["primary"],
                         hover_color=C["primary_hover"], checkmark_color=C["text_inverse"], **kw)
    if checked:
        cb.select()
    return cb


def radio(master, text: str, value: str, variable, **kw) -> ctk.CTkRadioButton:
    return ctk.CTkRadioButton(master, text=text, value=value, variable=variable, font=font("body"),
                              text_color=C["text"], radiobutton_width=20, radiobutton_height=20,
                              border_width_unchecked=2, border_width_checked=6,
                              border_color=C["line_strong"], fg_color=C["primary"],
                              hover_color=C["primary_hover"], **kw)


class Toggle(ctk.CTkFrame):
    """On/off switch: pill track, inset round knob.
    Drawn as antialiased Pillow images because CTkSwitch can't inset its knob (a white knob
    vanishes on white cards). Same API as CTkSwitch: get() -> 1/0, select(), deselect(),
    toggle(), command callback. Space toggles when focused.
    """

    W, H, INSET = 40, 22, 3
    _cache: dict = {}

    def __init__(self, master, text: str = "", on: bool = False, command=None, **_kw):
        super().__init__(master, fg_color="transparent")
        self._on = bool(on)
        self._hover = False
        self._enabled = True
        self._command = command
        self._img = ctk.CTkLabel(self, text="", width=self.W, height=self.H, cursor="hand2")
        self._img.pack(side="left")
        self._txt = None
        if text:
            self._txt = ctk.CTkLabel(self, text=text, font=font("body"), text_color=C["text"],
                                     cursor="hand2")
            self._txt.pack(side="left", padx=(SP[300], 0))
        for w in filter(None, (self._img, self._txt)):
            w.bind("<Button-1>", lambda _e: self.toggle())
            w.bind("<Enter>", lambda _e: self._set_hover(True))
            w.bind("<Leave>", lambda _e: self._set_hover(False))
        tkinter.Frame.configure(self, takefocus=True)
        self.bind("<space>", lambda _e: self.toggle())
        self._render()

    # --- CTkSwitch-compatible API -------------------------------------------
    def get(self) -> int:
        return int(self._on)

    def select(self):
        self._on = True
        self._render()

    def deselect(self):
        self._on = False
        self._render()

    def toggle(self):
        if not self._enabled:
            return
        self._on = not self._on
        self._render()
        if self._command:
            self._command()

    def set_enabled(self, enabled: bool):
        self._enabled = enabled
        if self._txt:
            self._txt.configure(text_color=C["text"] if enabled else C["disabled"])
        self._render()

    # --- drawing --------------------------------------------------------------
    def _set_hover(self, on: bool):
        self._hover = on and self._enabled
        self._render()

    def _colors(self, mode: int):
        """(track, knob) for light (0) / dark (1)."""
        if not self._enabled:
            return C["disabled"][mode], C["base"][mode]
        if self._on:
            track = (C["primary_hover"] if self._hover else C["primary"])[mode]
            return track, "#FFFFFF"
        track = (C["text"] if self._hover else C["line_strong"])[mode]
        return track, C["base"][mode]

    @classmethod
    def _make_image(cls, on: bool, track: str, knob: str):
        key = (on, track, knob)
        if key not in cls._cache:
            from PIL import Image, ImageDraw
            s = 4                                   # supersample, then shrink = antialiased
            w, h, i = cls.W * s, cls.H * s, cls.INSET * s
            img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=track)
            k = h - 2 * i
            x = w - i - k if on else i
            d.ellipse((x, i, x + k, i + k), fill=knob)
            # high-res source; CTkImage downsamples to (W, H) * widget scaling
            cls._cache[key] = img
        return cls._cache[key]

    def _render(self):
        light = self._make_image(self._on, *self._colors(0))
        dark = self._make_image(self._on, *self._colors(1))
        self._image = ctk.CTkImage(light_image=light, dark_image=dark, size=(self.W, self.H))
        self._img.configure(image=self._image)


def toggle(master, text: str, on: bool = False, command=None, **kw) -> Toggle:
    return Toggle(master, text, on, command, **kw)


def slider(master, from_=0, to=100, steps=None, command=None, **kw) -> ctk.CTkSlider:
    return ctk.CTkSlider(master, from_=from_, to=to, number_of_steps=steps, command=command,
                         height=18, fg_color=C["line"], progress_color=C["primary"],
                         button_color=C["primary"], button_hover_color=C["primary_hover"], **kw)


def progress(master, **kw) -> ctk.CTkProgressBar:
    p = ctk.CTkProgressBar(master, height=6, corner_radius=3, fg_color=C["line"],
                           progress_color=C["primary"], **kw)
    p.set(0)
    return p


def mark_invalid(widget, invalid: bool = True):
    """Red border on an entry/select/textarea that failed validation."""
    widget.configure(border_color=C["danger"] if invalid else C["line_strong"])


# =============================================================================
# DISPLAY COMPONENTS
# =============================================================================
class Card(ctk.CTkFrame):
    """White surface with 8px radius and weak border."""

    def __init__(self, master, padding: int = SP[800], **kw):
        super().__init__(master, fg_color=C["base"], corner_radius=RADIUS_M,
                         border_width=1, border_color=C["line"], **kw)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.grid(row=0, column=0, sticky="nsew", padx=padding, pady=padding)
        self.body.grid_columnconfigure(0, weight=1)


def headline(master, text: str, level: str = "h1"):
    return ctk.CTkLabel(master, text=text, font=font(level), text_color=C["text"], anchor="w")


def text(master, value: str, weak: bool = False, wrap: int = 0, **kw):
    return ctk.CTkLabel(master, text=value, font=font("body"), anchor="w", justify="left",
                        text_color=C["text_weaker"] if weak else C["text"],
                        wraplength=wrap, **kw)


def divider(master, vertical: bool = False, on_header: bool = False):
    color = C["line_inverse"] if on_header else C["line"]
    # NB: CTkFrame defaults to 200x200, so always set BOTH dimensions on thin frames.
    if vertical:
        return ctk.CTkFrame(master, width=1, height=1, corner_radius=0, fg_color=color)
    return ctk.CTkFrame(master, width=1, height=1, corner_radius=0, fg_color=color)


TAG_STYLES = {   # variant: (background, text)
    "primary": (C["primary_subtle"], C["primary"]),
    "neutral": (C["canvas"], C["text_weak"]),
    "success": (C["success_weak"], C["success"]),
    "warning": (C["warning_weak"], C["warning"]),
    "danger":  (C["danger_weak"], C["danger"]),
    "info":    (C["info_weak"], C["info"]),
}


def tag(master, value: str, variant: str = "neutral"):
    """Small rounded label. Use for status values in tables."""
    bg, fg = TAG_STYLES[variant]
    return ctk.CTkLabel(master, text=value, font=font("small"), fg_color=bg, text_color=fg,
                        corner_radius=RADIUS_S, height=22, padx=SP[200])


class StatTile(Card):
    """KPI number tile."""

    def __init__(self, master, label: str, value: str, note: str = "", variant: str = "success"):
        super().__init__(master, padding=SP[600])
        ctk.CTkLabel(self.body, text=label, font=font("label"), text_color=C["text_weaker"],
                     anchor="w").grid(row=0, column=0, sticky="ew")
        self.value = ctk.CTkLabel(self.body, text=value, font=font("h1"), text_color=C["text"],
                                  anchor="w")
        self.value.grid(row=1, column=0, sticky="ew", pady=(SP[100], SP[100]))
        if note:
            tag(self.body, note, variant).grid(row=2, column=0, sticky="w")


class UnderlineTabs(ctk.CTkFrame):
    """Tabs with primary underline on the active tab.
    Usage: tabs = UnderlineTabs(parent, ["Tab 1", "Tab 2"]); frame = tabs.tab("Tab 1")
    """

    def __init__(self, master, names: list[str], command: Callable[[str], None] | None = None):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._command = command
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew")
        divider(self).grid(row=1, column=0, sticky="ew")
        self._buttons, self._lines, self._frames = {}, {}, {}
        for i, name in enumerate(names):
            bar.grid_columnconfigure(i, weight=1, uniform="tabs")
            b = ctk.CTkButton(bar, text=name, height=HEIGHT + 8, corner_radius=0, font=font("body"),
                              fg_color="transparent", hover_color=C["quiet_hover"],
                              text_color=C["text"], command=lambda n=name: self.select(n))
            b.grid(row=0, column=i, sticky="ew")
            line = ctk.CTkFrame(bar, width=1, height=2, corner_radius=0, fg_color="transparent")
            line.grid(row=1, column=i, sticky="ew")
            frame = ctk.CTkFrame(self, fg_color="transparent")
            frame.grid(row=2, column=0, sticky="nsew", pady=(SP[400], 0))
            self._buttons[name], self._lines[name], self._frames[name] = b, line, frame
        self.current = ""
        if names:
            self.select(names[0])

    def tab(self, name: str) -> ctk.CTkFrame:
        return self._frames[name]

    def select(self, name: str):
        self.current = name
        for n, b in self._buttons.items():
            active = n == name
            b.configure(text_color=C["primary"] if active else C["text"])
            self._lines[n].configure(fg_color=C["primary"] if active else "transparent")
        self._frames[name].tkraise()
        if self._command:
            self._command(name)


class Notification(ctk.CTkFrame):
    """Inline banner. variant: info|success|warning|danger"""

    GLYPH = {"info": ICON["info"], "success": ICON["check"],
             "warning": ICON["warning"], "danger": ICON["warning"]}

    def __init__(self, master, message: str, variant: str = "info", closable: bool = True):
        bg, fg = TAG_STYLES[variant]
        super().__init__(master, fg_color=bg, corner_radius=RADIUS_S)
        self.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(self, text="", image=icon(self.GLYPH[variant], fg, 16)
                     ).grid(row=0, column=0, padx=(SP[400], SP[300]), pady=SP[300])
        ctk.CTkLabel(self, text=message, font=font("body"), text_color=C["text"], anchor="w",
                     justify="left").grid(row=0, column=1, sticky="ew", pady=SP[300])
        if closable:
            ctk.CTkButton(self, text="", image=icon(ICON["close"], C["text"], 14), width=28, height=28,
                          corner_radius=14, fg_color="transparent", hover_color=C["base"],
                          command=self.destroy
                          ).grid(row=0, column=2, padx=SP[200])


class ConfirmDialog(ctk.CTkToplevel):
    """Modal confirm.
    Usage: if ConfirmDialog(app, "Delete row?", "This cannot be undone.", danger=True).result: ...
    """

    def __init__(self, master, title: str, message: str, confirm_text: str = "Confirm",
                 danger: bool = False):
        super().__init__(master)
        self.result = False
        self.title(title)
        self.resizable(False, False)
        self.configure(fg_color=C["base"])
        self.transient(master)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=SP[800], pady=SP[800])
        headline(body, title, "h3").pack(anchor="w")
        text(body, message, weak=True, wrap=360).pack(anchor="w", pady=(SP[200], SP[800]))
        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x")
        (danger_button if danger else primary_button)(row, confirm_text, self._yes).pack(side="right")
        secondary_button(row, "Cancel", self.destroy).pack(side="right", padx=(0, SP[400]))

        self.bind("<Escape>", lambda _e: self.destroy())
        self.after(10, self._center)
        self.grab_set()
        self.wait_window()

    def _center(self):
        self.update_idletasks()
        m = self.master
        x = m.winfo_rootx() + (m.winfo_width() - self.winfo_width()) // 2
        y = m.winfo_rooty() + (m.winfo_height() - self.winfo_height()) // 3
        self.geometry(f"+{x}+{y}")

    def _yes(self):
        self.result = True
        self.destroy()


# =============================================================================
# APP SHELL PIECES  — header + side navigation
# =============================================================================
class Header(ctk.CTkFrame):
    """Dark top bar: product name | top navigation ... | divider | action area."""

    def __init__(self, master, product_name: str):
        super().__init__(master, height=HEADER_HEIGHT, corner_radius=0, fg_color=C["header"])
        self.grid_propagate(False)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(self, text=product_name, font=font("product"), text_color=C["text_inverse"]
                     ).grid(row=0, column=0, padx=(SP[600], SP[800]), sticky="w")
        self.nav = ctk.CTkFrame(self, fg_color="transparent")
        self.nav.grid(row=0, column=2, sticky="nse")
        divider(self, vertical=True, on_header=True).grid(row=0, column=3, sticky="ns",
                                                         padx=SP[600], pady=SP[400])
        self.actions = ctk.CTkFrame(self, fg_color="transparent")
        self.actions.grid(row=0, column=4, sticky="e", padx=(0, SP[600]))
        self._nav_items: dict[str, tuple[ctk.CTkButton, ctk.CTkFrame]] = {}

    def add_nav(self, key: str, label: str, command):
        col = len(self._nav_items)
        b = ctk.CTkButton(self.nav, text=label, height=HEADER_HEIGHT - 3, corner_radius=0,
                          font=font("body_b"), fg_color="transparent", hover_color=C["line_inverse"],
                          text_color=C["text_inverse_weak"], width=110, command=command)
        b.grid(row=0, column=col, sticky="ns")
        bar = ctk.CTkFrame(self.nav, width=1, height=3, corner_radius=0, fg_color="transparent")
        bar.grid(row=1, column=col, sticky="ew", padx=SP[400])
        self._nav_items[key] = (b, bar)

    def set_active(self, key: str):
        for k, (b, bar) in self._nav_items.items():
            on = k == key
            b.configure(text_color=C["text_inverse"] if on else C["text_inverse_weak"])
            bar.configure(fg_color=C["text_inverse"] if on else "transparent")

    def add_action(self, name: str, command, tooltip: str = "") -> ctk.CTkButton:
        b = icon_button(self.actions, name, command, on_header=True, size=20)
        b.pack(side="left", padx=SP[100])
        return b

    def add_avatar(self, initials: str, command=None) -> ctk.CTkButton:
        b = ctk.CTkButton(self.actions, text=initials, width=32, height=32, corner_radius=16,
                          font=font("label"), fg_color=C["text_inverse"], hover_color=C["text_inverse_weak"],
                          text_color=C["header"], command=command)
        b.pack(side="left", padx=(SP[300], 0))
        return b


class Launcher(ctk.CTkFrame):
    """Full-window home screen: hero image + dark gradient, centered title, glass tiles.

    tiles: list of (title, description, accent_hex, command). Use PALETTE accents, e.g.
           PALETTE["cornflower"], PALETTE["terracotta"], PALETTE["yellow_orange"], PALETTE["viola"].
    image_path: optional background photo; falls back to a dark gray gradient.
    Everything is drawn on one canvas: tiles are composited into the photo (real see-through
    glass with smooth corners), because Tk widgets can't be transparent.
    """

    GLASS = (0x23, 0x23, 0x23, 140)          # eerie_black at 55%
    GLASS_HOVER = (0x38, 0x38, 0x38, 191)    # mine_shaft at 75%
    BORDER = (255, 255, 255, 64)             # white at 25%
    BORDER_HOVER = PALETTE["cerulean_frost"]
    TILE_W, TILE_H, GAP, RADIUS = 320, 110, 16, 10
    EXIT = 40
    COLUMNS = 2
    SS = 4                                   # supersampling for smooth corners

    def __init__(self, master, title: str, subtitle: str, tiles, image_path: str | None = None,
                 on_exit=None):
        super().__init__(master, corner_radius=0, fg_color=PALETTE["eerie_black"])
        self._image_path = image_path
        self._title, self._subtitle = title, subtitle
        self._tiles = list(tiles)
        self._on_exit = on_exit
        self._images = []           # keeps PhotoImages alive
        self._size = (0, 0)
        self._job = None
        self.cv = ctk.CTkCanvas(self, highlightthickness=0, bd=0, bg=PALETTE["eerie_black"])
        self.cv.place(x=0, y=0, relwidth=1, relheight=1)
        self.cv.bind("<Configure>", self._on_resize)

    def _on_resize(self, e):
        if (e.width, e.height) == self._size:
            return
        self._size = (e.width, e.height)
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(60, self._render)

    def _background(self, w, h) -> Image.Image:
        img = None
        if self._image_path:
            try:
                img = Image.open(self._image_path).convert("RGB")
                scale = max(w / img.width, h / img.height)        # cover, like UniformToFill
                img = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1))
                left, top = (img.width - w) // 2, (img.height - h) // 2
                img = img.crop((left, top, left + w, top + h))
            except OSError:
                img = None
        if img is None:
            img = Image.new("RGB", (w, h), PALETTE["eerie_black"])
            ImageDraw.Draw(img).ellipse((w * 0.4, -h * 0.6, w * 1.6, h * 0.9), fill=PALETTE["mine_shaft"])
        overlay = Image.new("RGBA", (w, h))   # #171717 from 25% (top) to 70% (bottom)
        d = ImageDraw.Draw(overlay)
        for y in range(h):
            d.line([(0, y), (w, y)], fill=(23, 23, 23, int(0x40 + (0xB3 - 0x40) * y / h)))
        return Image.alpha_composite(img.convert("RGBA"), overlay)

    def _glass(self, bg: Image.Image, box, radius, fill, border, scale, accent=None) -> ImageTk.PhotoImage:
        """Rounded glass panel composited onto the background crop at box (x0, y0, x1, y1)."""
        x0, y0, x1, y1 = box
        w, h, k = x1 - x0, y1 - y0, self.SS
        layer = Image.new("RGBA", (w * k, h * k))
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle((0, 0, w * k - 1, h * k - 1), radius * k, fill=fill,
                            outline=border, width=max(1, round(scale)) * k)
        if accent:   # 4px strip, inset 20 / 16 like the Avalonia tile padding
            ax, ay = int(20 * scale) * k, int(16 * scale) * k
            d.rounded_rectangle((ax, ay, ax + int(4 * scale) * k, h * k - ay), 2 * k, fill=accent)
        layer = layer.resize((w, h), Image.LANCZOS)
        return ImageTk.PhotoImage(Image.alpha_composite(bg.crop(box), layer))

    def _hotspot(self, tag, box, normal, hover, item, command):
        """Swap the panel image on hover; click runs command. Leave is checked against the box,
        because moving onto the text items inside sends Leave/Enter pairs."""
        cv = self.cv

        def inside():
            x, y = cv.winfo_pointerx() - cv.winfo_rootx(), cv.winfo_pointery() - cv.winfo_rooty()
            return box[0] <= x < box[2] and box[1] <= y < box[3]

        def enter(_e):
            cv.itemconfigure(item, image=hover)
            cv.configure(cursor="hand2")

        def leave(_e):
            self.after(15, lambda: inside() or (cv.itemconfigure(item, image=normal), cv.configure(cursor="")))

        cv.tag_bind(tag, "<Enter>", enter)
        cv.tag_bind(tag, "<Leave>", leave)
        cv.tag_bind(tag, "<Button-1>", lambda _e: command())

    def _render(self):
        self._job = None
        w, h = self._size
        if w < 10 or h < 10:
            return
        cv = self.cv
        cv.delete("all")
        bg = self._background(w, h)
        photo = ImageTk.PhotoImage(bg)
        self._images = [photo]
        cv.create_image(0, 0, image=photo, anchor="nw")
        scale = ctk.ScalingTracker.get_widget_scaling(self)
        tw, th, gap = (int(v * scale) for v in (self.TILE_W, self.TILE_H, self.GAP))
        rows = (len(self._tiles) + self.COLUMNS - 1) // self.COLUMNS
        block_h = int(110 * scale) + rows * th + (rows - 1) * gap
        top = max(int(20 * scale), (h - block_h) // 2)
        fam = font().cget("family")
        cv.create_text(w // 2, top, text=self._title, fill="#FFFFFF", anchor="n",
                       font=(fam, -int(32 * scale), "bold"))
        cv.create_text(w // 2, top + int(48 * scale), text=self._subtitle, fill=PALETTE["alto"],
                       anchor="n", font=(fam, -int(14 * scale)))
        grid_w = self.COLUMNS * tw + (self.COLUMNS - 1) * gap
        x0, y0 = (w - grid_w) // 2, top + int(110 * scale)
        for i, (title, desc, accent, command) in enumerate(self._tiles):
            r, c = divmod(i, self.COLUMNS)
            tx, ty = x0 + c * (tw + gap), y0 + r * (th + gap)
            box = (tx, ty, tx + tw, ty + th)
            rad = self.RADIUS * scale
            normal = self._glass(bg, box, rad, self.GLASS, self.BORDER, scale, accent)
            hover = self._glass(bg, box, rad, self.GLASS_HOVER, self.BORDER_HOVER, scale, accent)
            self._images += [normal, hover]
            tag = f"tile{i}"
            item = cv.create_image(tx, ty, image=normal, anchor="nw", tags=tag)
            text_x, mid = tx + int(40 * scale), ty + th // 2
            cv.create_text(text_x, mid - int(4 * scale), text=title, fill="#FFFFFF", anchor="sw",
                           font=(fam, -int(18 * scale), "bold"), tags=tag)
            cv.create_text(text_x, mid + int(4 * scale), text=desc, fill=PALETTE["alto"], anchor="nw",
                           font=(fam, -int(12 * scale)), width=int(256 * scale), tags=tag)
            self._hotspot(tag, box, normal, hover, item, command)
        if self._on_exit:
            e = int(self.EXIT * scale)
            box = (w - int(24 * scale) - e, h - int(24 * scale) - e, w - int(24 * scale), h - int(24 * scale))
            normal = self._glass(bg, box, RADIUS_M * scale, self.GLASS, self.BORDER, scale)
            hover = self._glass(bg, box, RADIUS_M * scale, self.GLASS_HOVER, self.BORDER_HOVER, scale)
            x_icon = ImageTk.PhotoImage(_tint(ICON["close"], "#FFFFFF").resize((int(18 * scale),) * 2, Image.LANCZOS))
            self._images += [normal, hover, x_icon]
            item = cv.create_image(box[0], box[1], image=normal, anchor="nw", tags="exit")
            cv.create_image((box[0] + box[2]) // 2, (box[1] + box[3]) // 2, image=x_icon, tags="exit")
            self._hotspot("exit", box, normal, hover, item, self._on_exit)


class SideNavigation(ctk.CTkFrame):
    """White left column of items with dividers; active item = primary text + left bar."""

    def __init__(self, master):
        super().__init__(master, width=SIDE_NAV_WIDTH, corner_radius=0, fg_color=C["base"])
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self._items: dict[str, tuple[ctk.CTkFrame, ctk.CTkLabel, ctk.CTkLabel, ctk.CTkFrame]] = {}
        self._edge = divider(self, vertical=True)
        self._edge.place(relx=1.0, rely=0, relheight=1.0, anchor="ne")

    def clear(self):
        for w in self.winfo_children():
            if w is not self._edge:
                w.destroy()
        self._items.clear()

    def add_item(self, key: str, label: str, name: str, command):
        row = len(self._items) * 2
        item = ctk.CTkFrame(self, height=SIDE_NAV_ITEM_HEIGHT, corner_radius=0, fg_color="transparent")
        item.grid(row=row, column=0, sticky="ew", padx=(0, 1))
        item.grid_propagate(False)
        item.grid_rowconfigure(0, weight=1)
        item.grid_columnconfigure(2, weight=1)
        bar = ctk.CTkFrame(item, width=2, height=1, corner_radius=0, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ns")
        ic = ctk.CTkLabel(item, text="", image=icon(name, C["text"]), width=24)
        ic.images = (icon(name, C["text"]), icon(name, C["primary"]))   # (normal, active)
        ic.grid(row=0, column=1, padx=(SP[600], SP[300]))
        lb = ctk.CTkLabel(item, text=label, font=font("body"), text_color=C["text"], anchor="w")
        lb.grid(row=0, column=2, sticky="ew")
        divider(self).grid(row=row + 1, column=0, sticky="ew", padx=(0, 1))

        for w in (item, ic, lb):
            w.bind("<Button-1>", lambda _e: command())
            w.bind("<Enter>", lambda _e, f=item: f.configure(fg_color=C["quiet_hover"]))
            w.bind("<Leave>", lambda _e, f=item: f.configure(fg_color="transparent"))
            w.configure(cursor="hand2")
        self._items[key] = (item, ic, lb, bar)

    def set_active(self, key: str):
        for k, (_item, ic, lb, bar) in self._items.items():
            on = k == key
            color = C["primary"] if on else C["text"]
            ic.configure(image=ic.images[on])
            lb.configure(text_color=color)
            bar.configure(fg_color=C["primary"] if on else "transparent")
