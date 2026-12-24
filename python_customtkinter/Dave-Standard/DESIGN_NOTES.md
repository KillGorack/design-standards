# Python + CustomTkinter / Dave-Standard: Design Notes (v0.2)

Dave's personal look for side projects (work tools use `../Corporate-Dystopia`).
Taken from **LULIM** (the Ollama chat app): quiet,
flat and content-first. **Read `../../UI_RULES.md` first**: the layout, text, settings, alignment and scrolling
rules shared by every Dave-Standard app. This file covers the Python mechanics.

| File | Role |
|------|------|
| `dave_theme.py` | Tokens + components. **Don't edit per app.** Fix it here. |
| `template_app.py` | Runnable sample (a "Logbook"). **Copy this** to start a new app. |
| `icons/` | Lucide icons as 96×96 white PNG masks (stroke 1.25) (ISC license in `icons/LICENSE`), plus the app-drawn `info.png` |
| `icon.png` | Window icon (LULIM's) |

## 1. Character (what makes it "Dave")
- **Floating panels.** Rounded `surface` panels sit on a `window` background with a **10px gutter**
  around and between them. No header bar, no status bar, no borders.
- **Flat icon buttons.** Just the icon, filled with `hover` on mouse-over. Groups are split by a thin 1px `rule`.
- **No loud accent color.** Buttons are neutral (`button`). Color carries meaning only: `error` red,
  `link` blue, `success` green.
- **Quiet controls.** Dropdowns are one-tone pills (`hover` fill). Search fields are borderless on `hover`.
- **Two themes with personality:** neutral charcoal for **dark** (the default) and warm parchment for **light**.
- **Words, not chrome.** Brief status notes appear in the toolbar's empty middle, actions under
  content are text links (Copy · Delete), and every icon has a tooltip with its shortcut. Explanations are
  hover **(i)** icons, never note text in the layout.

## 2. Colors: `C["token"]` (light, dark)
| Token | Light | Dark | Use |
|-------|-------|------|-----|
| `window` | #bdb5a3 | #262626 | Window background / gutters |
| `surface` | #ded6c3 | #171717 | Every panel, dialog sections, tooltips |
| `panel_border` | #a69d89 | #333333 | 1px stroke around every panel and text area |
| `text` | #332d24 | #b1b1b1 | Normal text, icons |
| `text_strong` | #252118 | #d4d4d4 | Headings, main content |
| `muted` | #6b6252 | #8f8f8f | Hints, timestamps, notes, quiet icons (trash) |
| `hover` | #cbc2ae | #333333 | Hover fill, selected row, search/dropdown fill |
| `button` / `button_hover` | #8c806b / #756a58 | #525252 / #737373 | Filled buttons, checkbox, slider fill |
| `rule` | #b3a990 | #3a3a3a | 1px dividers, tooltip border |
| `error` | #a33a2a | #f87171 | Errors, armed delete, recording |
| `link` | #2f5d8a | #8ab4f8 | Text links |
| `success` | #4d6a2c | #a3b88a | OK states |
| `bubble` / `bubble_text` | #c9c0aa / #252118 | #2e2e2e / #b1b1b1 | Raised chip / chat bubble |
| `scrollbar` / `_hover` | #a89e8a / #8c806b | #404040 / #525252 | Scrollbars |
| `code_*`, `syn_*` | see file | see file | Code blocks + syntax highlighting |

For plain Tk widgets (tk.Menu, tk.Frame, tooltips) use `cur("token")` for the current-mode value,
and `on_theme_change(fn)` to recolor them on a switch.

## 3. Type and metrics
- Font: the **platform UI font** (`ui_family()`: Segoe UI on Windows, the system font on Linux).
- `FONT_SIZE` 13 for body text. **Ctrl + / Ctrl − / Ctrl 0** zoom between 9 and 24. Save the chosen size in settings.
- Headings = bold, +4px. Notes and timestamps = muted, −2px.
- `GUTTER` 10 · `INSET` 14 (inside a panel) · `RADIUS` 6 · icon buttons 32×32 with 18px icons · list-row icons 16px.

## 4. Layout (LULIM, the sample's frame; see 4a)
```
+-----------+-------------------------------------------------+
| [search]  |  content panel (scrolls)                        |
|  item   🗑 |                                                 |
|  item   🗑 +-------------------------------------------------+
|  sidebar  | [≡][✎] |       status note  [dropdown][📜] | [⚙][☀] |  toolbar panel
| (250 px)  +-------------------------------------------------+
|           |  input box  (Enter = submit, Shift+Enter = newline) |
+-----------+-------------------------------------------------+
```
- Toolbar order: **navigation and create on the left**, a status note in the stretchy middle,
  **context controls** (dropdown, per-item actions) next, then a divider, then **app controls**
  (settings, theme) on the far right.
- The sidebar can hide (**Ctrl+B**). Remember its state in settings.
- The theme button shows the theme you'd switch **to** (sun while dark, moon while light).

## 4a. The layout is an example, not a rule
The Logbook frame (sidebar list with search on top, content panel, toolbar, input box at the bottom)
is **one** layout that suits list-plus-content apps like LULIM. **Don't force a new app into it.**
What makes an app "Dave" is the **look and behavior**, not that frame:

**Keep (always):** the color tokens and both themes · floating rounded panels on the window color
with the 10px gutter · flat icon buttons with tooltips · neutral buttons and color only for meaning ·
quiet dropdowns and borderless fields · toolbar notes for feedback · two-click delete ·
toggling window buttons · remembered settings · the standard shortcuts that apply.

**Choose per app (whatever fits the job):**
- **Panels:** any number and arrangement. Pick a sidebar or none, one big panel, a 2×2 grid, or a split view.
- **Input box:** only if the app is "type and submit" (chat, log, command). Otherwise leave it out.
- **Sidebar:** a list of items (with search and trash) **or** page navigation (rows that open
  pages, with no trash), or none at all.
- **Toolbar:** top or bottom, or several small ones. Keep the order of groups: navigation | note | context | app.
- **Pages:** several screens are fine. Swap the content panel(s) the way the Corporate Dystopia templates swap pages.
- **Any element from the other templates** (Corporate Dystopia: forms with field labels, tables with striped
  rows and tags, tabs, KPI/stat tiles, charts, progress, master/detail, dialogs) can be used. Build it from
  Dave tokens and components: `Panel` instead of `Card`, `hover` for stripes and selection, neutral
  `button`, `muted` labels, and brand-free charts using `syn_*` and `link`/`success`/`error` colors.

When an app needs an element that isn't in `dave_theme`/`Dave.xaml` yet, add it there (not in the
app) so the next project gets it too, and note it in the changelog.

## 5. Components (`dave_theme.py`)
| Need | Use |
|------|-----|
| Any container | `Panel(master)` |
| Toolbar with groups | `Toolbar` → `.add(widget)`, `.divider()`, `.stretch()`, `.add(w, last=True)`, `.note("Saved")` |
| Icon button | `icon_button(master, "settings", cmd, tooltip="Settings (Ctrl+,)")`; swap with `set_icon()` |
| Icon image | `icon(name, tone="text"/"muted"/"error", size)`, which follows the theme automatically |
| Filled button | `button(master, "Save", cmd)` (neutral) |
| Text link | `link(master, "Copy", cmd, tone="link"/"muted")` |
| Inputs | `search_entry`, `entry`, `textbox`, `quiet_select`, `checkbox`, `slider` |
| Sidebar list | `ItemList(title=, on_open=, on_delete=, menu_items=, matches=)`, with search and two-click trash |
| Settings dialog | `FormWindow(...)` → `.section()`, `.field(label, widget, tip="")`, `.menu/.slider/.check/.text`, `.finish()` |
| Settings rows inside any panel | `Form(panel)` → `.heading("Box")`, `.row("Padding", widget, tip="…", key="padding")`, `.show("padding", False)`. One pattern: label left, control right; hide (never grey out) what doesn't apply |
| Hover explanation | `info(master, "text")`: the only place explanations live |
| Confirm | `ask(master, title, message, "Delete", danger=True)` |
| Button that opens a window | `toggle_window(owner, "key", build_fn)`: a second click closes it and never stacks copies |
| Right-click menu | `themed_menu(master)` + `popup(menu, event)` |
| Tooltip | `Tooltip(widget, "text" or lambda: "dynamic")` |
| Scrolling | `autohide_scrollbar(scrollable_frame)` on **every** scrollable area: scrollbar only when content overflows, and the mouse wheel works |
| Settings file | `Settings(APP_NAME)`, a dict that saves itself to `%APPDATA%\APP_NAME\settings.json` |
| Theme | `setup(mode)` once, then `set_mode("light"/"dark")` |

## 6. Behavior rules
- **Buttons that open a window toggle it.** Click once to open, click again (or use the shortcut) to close.
  Never open a second copy. Use `toggle_window()`, where the build function returns the window.
- **Destructive actions take two clicks** (the trash turns red, and a second click deletes; it disarms
  after 3s) or an `ask()`. No confirm boxes for small things.
- **Feedback goes in the toolbar note** (`bar.note("Copied")`), which clears itself after 3s. Errors use `tone="error"`.
- Shortcuts every app gets: Ctrl+N new · Ctrl+B sidebar · Ctrl+F search (Esc clears) ·
  Ctrl+, settings · Ctrl +/−/0 zoom · Esc cancels/closes.
- Remember window geometry, theme, sidebar state, font size, and the last choices in dropdowns.
- Optional features (mic, speech, attach) only show their button when the feature is available.
- Hide controls that don't apply to the current context; don't grey them out. Start in the plain default view, and
  show the view's name with a way back when you're not in it. More in `../../UI_RULES.md`.
- Long work runs in a thread or `after()` loop. Never block the UI.

## 7. Starting a new app
1. Copy `dave_theme.py`, `icons/`, `icon.png` and `template_app.py`.
2. Set `APP_NAME` and `APP_TITLE`. **`APP_NAME` must be unique per app:** it's the data folder name
   (`~/.local/share/<APP_NAME>` on Linux, `%APPDATA%\<APP_NAME>` on Windows), and two apps sharing one
   overwrite each other's files. The Avalonia port uses `DaveTemplateAvalonia`.
3. Replace the Logbook parts: data load/save, `render()`, toolbar context controls, settings sections.
4. Run `python template_app.py`. Check both themes with the sun/moon button.
5. To install it with pipx, follow [`../PACKAGING.md`](../PACKAGING.md).

**Adding icons:** take the SVG from lucide.dev, set `stroke-width="1.25"`, convert it to a **96×96 white PNG** in `icons/`,
then use `icon("name")`.

## 8. Gotchas
- Avalonia sibling: `../../c#_Avalonia/Dave-Standard/` uses the same tokens. Change values in both places.
- CTk won't draw a 1px-wide frame. `divider()` is a plain `tk.Frame` recolored through `on_theme_change`.
- Tooltips poll the pointer instead of using `<Leave>`, because CTk widgets are several Tk widgets.
- `CTkToplevel` finishes setting itself up late. Focus it with `after(150, win.focus)`.
- CTkScrollableFrame always shows its scrollbar. Use `autohide_scrollbar()` on every one: it also fixes the next two.
- **Mouse wheel (CTk 6 + Tk ≥ 8.7 on Linux):** CTk only listens for Button-4/5, but Tk sends `<MouseWheel>`, so the wheel did
  nothing. `autohide_scrollbar` adds the missing handler (Windows, macOS and old Tk already worked).
- **Never `bind("<Configure>", fn)` on a CTkScrollableFrame without `add="+"`.** It replaces CTk's own binding, the
  scroll region is never set, and the area can't scroll. (`template_app.py` had this bug; `autohide_scrollbar` now
  re-sets the region itself.)
- A CTkSlider draws its track `border_width` (6px) inside its widget. `Form` compensates so a slider's track lines up
  with dropdowns and entries (`SLIDER_INSET`). If you grid a slider yourself, offset the other controls by the same amount.
- All of the Corporate Dystopia gotchas (`../Corporate-Dystopia/DESIGN_NOTES.md` §9) apply here too.

## Open items
- Only LULIM's 11 icons (plus `info`) are included (mic, moon, panel-left, paperclip, scroll-text, settings,
  square-pen, sun, trash-2, volume-2, volume-x). Add more as apps need them.
- No table/grid component yet. If one is needed, borrow Corporate Dystopia's striped rows, restyled with these tokens.
- The chat bubble and the streaming Markdown renderer (LULIM `render.py`) are not ported. Copy them
  from LULIM for chat-style apps.

## Changelog
- **v0.2** (2026-11-23): added `UI_RULES.md` (shared rules). New `info()` hover tip and `Form` rows; `FormWindow` uses tips
  instead of note text; `autohide_scrollbar` now also fixes the Linux mouse wheel and the scroll region; slider
  track alignment; template's `<Configure>` bind fixed. `INSET` constant. From the Icon Library app.
- **v0.1.2** (2026-10-16): §4a: the layout is an example; any panel arrangement and any element from the other templates are allowed.
- **v0.1.1** (2026-10-16): window buttons toggle (`toggle_window`). Settings and Description no longer open duplicates.
- **v0.1** (2026-10-16): first version, from LULIM. Theme, components, Logbook sample.
