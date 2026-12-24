# Python + CustomTkinter / Corporate Dystopia: Design Notes (v0.4)

Rules for desktop tools (manager apps and similar) in the **Corporate Dystopia** look:
gray header, blue actions, white cards on a grey canvas, pill buttons.

| File | Role |
|------|------|
| `corporate_dystopia_theme.py` | Tokens + components. **Do not edit per app**; fix it here and every app benefits. |
| `template_app.py`  | Runnable sample app. **Copy this** to start a new app. |
| `assets/hero.png`  | Launcher background (optional; falls back to a dark gray gradient). |
| `assets/icons/`    | Lucide icons, 96×96 white PNG masks, stroke 1.25 (ISC licence in `assets/icons/LICENSE`). |

Avalonia sibling: `../../c#_Avalonia/Corporate-Dystopia/DESIGN_NOTES.md` uses the same tokens. Change values in both places.

## 1. Environment
- Python 3.13, `customtkinter` 6.x, `Pillow` (icons and launcher image). Linux, Windows or macOS.
- Font: **Verdana** (Windows, macOS), falling back to **DejaVu Sans**, its Linux look-alike.
  Icons are **Lucide** PNGs in `assets/icons/` (96×96 white masks, stroke 1.25, ISC licence), tinted by `icon(ICON["home"], color)`.
- Default mode: **light**. Dark mode must still work.
- Window: 1280×800 default, 1024×680 minimum.

## 2. Colors: never hard-code hex in an app
Use `C["token"]` (light/dark pairs that switch automatically) for all UI chrome.

| Token | Light | Use |
|-------|-------|-----|
| `canvas` | #F0F1F2 | Window background behind cards |
| `base` | #FFFFFF | Cards, side nav, inputs, dialogs |
| `header` | #232323 | Top header bar |
| `text` / `text_weaker` / `text_weakest` | #1B1E1F / #636A6D / #A8ADB3 | Body / meta and labels / placeholders |
| `line` | #DFE2E6 | Dividers, card borders |
| `line_strong` | #636A6D | Input borders |
| `primary` / `primary_hover` | #003C80 / #002D60 | Buttons, links, active nav, checks |
| `primary_subtle` | #EDF1F6 | Hover and selected row background |
| `success` / `warning` / `danger` / `info` | #0A7A2D / #B75E00 / #D01628 / #1477BD | Feedback text and icons |
| `*_weak` variants | pastel | Tag and banner backgrounds |

`BRAND[...]` is the brand palette: a gray ramp (#232323 base), a blue ramp (#00418C base), then
Terracotta, Cornflower and the other accents.
Use it **only** for charts (`CHART_SERIES` order), launcher tile accents, and illustrations.
Buttons use `primary` (#003C80), not BRAND.

## 3. Type, spacing, shape
- `font("h1"|"h2"|"h3"|"body"|"body_b"|"label"|"small"|"brand")`, sizes in px: 28/20/16/14/14/12/12/18.
- Field labels sit **above** inputs, in bold `label` style. Required fields get a **red asterisk**
  (`field_label(..., required=True)`).
- Spacing uses this scale only: `SP[100]`=4, `SP[200]`=8, `SP[300]`=12, `SP[400]`=16,
  `SP[600]`=24, `SP[800]`=32, `SP[1000]`=40.
  Card padding is 32–40. Gap between sections is 40. Gap between fields is 16.
- Corners: inputs 4px, cards and dialogs 8px, **buttons are pills** (radius = height/2).
- Control height: 36px.

## 4. Layout
```
Launcher (optional full-window home: photo + tiles)  --tile-->  App shell:
+--------------------------------------------------------------------+
| Product name     Section Section Section |  (home)(bell)(theme)(?)    |  Header #232323, 64px
+---------------+----------------------------------------------------+
| (icon) Page   |  H1 page title                     [Primary action]|
| (icon) Page   |  +------------- white Card -----------------------+|  canvas #F0F1F2
|  side nav     |  | H2 section ... fields ... [Cancel] [Save]       ||
|  260px white  |  +-------------------------------------------------+|
+---------------+----------------------------------------------------+
| * status message                                           clock    |  status bar
+--------------------------------------------------------------------+
```
- **Top nav = sections; side nav = pages in that section.** Configure both in `SECTIONS`.
- Active side-nav item: primary text and icon plus a 2px primary left bar. Active top-nav item: white text plus underline.
- Content always sits in `Card`s on the grey canvas, never directly on the canvas.
- Use `grid` for structure. `pack` is fine for button rows. Never mix the two in one parent.
- **Thin frames must set both `width=` and `height=`.** CTkFrame defaults to 200×200, which
  silently widens grid columns.

## 5. Components (in `corporate_dystopia_theme.py`)
| Need | Use |
|------|-----|
| Main action (one per area) | `primary_button` (filled primary pill) |
| Cancel / Back / Reset | `secondary_button` (outlined primary pill) |
| Low-emphasis or row action | `tertiary_button` (text only; red text for Delete) |
| Destructive confirm | `danger_button`, only inside `ConfirmDialog` |
| Icon-only | `icon_button(ICON["bell"], on_header=...)` |
| Inputs | `entry`, `textarea`, `select`, `checkbox`, `radio`, `toggle`, `slider` |
| Validation | `mark_invalid(widget)` → red border, plus a red message under the form |
| Containers | `Card`, `StatTile`, `UnderlineTabs`, `divider` |
| Status values | `tag(text, "success"/"warning"/"danger"/"info"/"primary"/"neutral")` |
| Banner message | `Notification(msg, variant)` |
| Confirm | `ConfirmDialog(app, title, msg, confirm_text, danger=True).result` |
| Shell | `Header`, `SideNavigation`, `Launcher` |

Button order: secondary on the left, **primary on the far right**. Delete is a red tertiary
button on the far left, away from Save.

**Custom-built widgets.** The built-in CTk widget couldn't match the look in these cases:
- `select` replaces CTkComboBox, whose arrow is chunky and whose right border can't be restyled.
  It shows a thin primary chevron and opens a themed list that supports the keyboard.
- `toggle` replaces CTkSwitch, which can't inset its knob, so a white knob disappeared on white
  cards. It draws Pillow images (4× supersampled, cached) for every state. The API is the same
  as CTkSwitch.

**Stroke weights.** Thin borders read as faint on desktop, so these were bumped up:
- Outlined (secondary) buttons: **2px**
- Unselected radio buttons: **2px**
- Inputs, cards, checkboxes: 1px

**Header actions:** Home · Notifications · Theme · Help. There is no user/initials avatar,
by design.

## 6. Page patterns in the template
| Page | Pattern | Copy when you need… |
|------|---------|---------------------|
| Dashboard | Heading + banner + KPI tiles + chart + progress + tabs | an overview screen |
| New record | One card form: H2 sections, 3- and 2-column fields, options, note | data entry |
| All records | Toolbar (search + filter) + striped table + tags + row delete | lists and grids |
| Directory | **Master/detail**: list on left, edit card on right | managing people or items |
| Appearance | Settings rows + brand palette swatches | settings |

## 7. Behavior rules
- Every action gives feedback through `app.status(msg, level)`.
- Validate on Save: highlight the bad fields and show one red line listing the problems.
- Ask before deleting with `ConfirmDialog`.
- Never block the UI thread. Use `after()` loops, or a thread that reports back via `after()`.
- Dates are shown as MM/DD/YYYY.
- `Ctrl+Q` quits. The Home icon returns to the launcher.

## 8. Starting a new app
1. Copy `template_app.py`, `corporate_dystopia_theme.py`, and `assets/` into the new project.
2. Edit `APP` (name, tagline), `SECTIONS`, and `LAUNCHER`. Set `LAUNCHER = None` to skip it.
3. Replace the sample pages: subclass `BasePage` (or `ScrollPage` for long forms),
   then set `nav_label` and `nav_icon`.
4. Run `python template_app.py`. Check both light and dark mode with the theme icon in the header.
5. To install it with pipx, follow [`../PACKAGING.md`](../PACKAGING.md).

## 9. CustomTkinter gotchas (read before building widgets)
- **Frames default to 200×200.** Always set both `width=` and `height=` on thin frames
  (bars, dividers, accent strips), or they silently widen grid columns.
- **Don't name methods `_draw`, `_set_appearance_mode`, `_set_scaling`, and similar.** CTk base
  classes call those internally. Use names like `_render` or `_make_image`.
- **`takefocus` isn't a CTk option.** Use `tkinter.Frame.configure(self, takefocus=True)`.
- **Nothing is see-through.** "transparent" means "parent's fg_color", not real transparency.
  To put text or rounded panels over an image, composite them into the image and draw on a canvas
  (see `Launcher`); a widget's rounded corners sit on a flat square of `bg_color`.
- **Wrapped widget ≠ CTk widget.** `Select` and `Toggle` are frames. Use their own API
  (`get`/`set`/`select`), not CTkComboBox/CTkSwitch kwargs.
- **Theme switching:** tuple colors update automatically. Anything drawn manually (canvas
  charts) must redraw in `on_theme_change()`.
- **Pills:** button `corner_radius` must be `height // 2`. `_button()` handles this when a
  custom `height=` is passed.
- **Verify visually.** Run the app and screenshot each page (`PIL.ImageGrab` on the window
  bbox) in light and dark mode. Many issues only show up rendered.
- **Don't name test scripts after stdlib modules** (`select.py`, `socket.py`…). They shadow
  the real module.

## Open items / ideas
- Disabled outlined buttons keep a primary border. Consider greying it to match the text.
- `Select` popups with more than 8 items scroll, but item height grew with padding; check that the last item isn't clipped.

## Changelog
- **v0.4** (2026-12-11): renamed from GROUP-UI to Corporate Dystopia. Gray header and blue `primary`;
  brand palette rows 1–2 are a gray and a blue ramp; Verdana / DejaVu Sans; Lucide PNG icons
  (stroke 1.25) instead of the Segoe icon font; grayscale launcher photo. Launcher tiles are drawn
  into the photo (see-through glass, clean corners). Runs on Linux.
- **v0.3** (2026-10-16): custom image-based `toggle`, 2px radio and secondary-button borders,
  header avatar removed, gotchas section added.
- **v0.2** (2026-10-16): new tokens, brand palette, header and side nav,
  launcher, master/detail page, custom select, tags, banners, and tabs.
- **v0.1** (2026-10-16): first generic draft (superseded).
