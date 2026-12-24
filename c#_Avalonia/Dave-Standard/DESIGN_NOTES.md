# C# Avalonia / Dave-Standard: Design Notes (v0.3)

Avalonia port of `../../python_customtkinter/Dave-Standard` (the LULIM look). It follows the **same rules**,
uses the **same token values**, and has the same sample app (Logbook). It runs on Linux, Windows and macOS.
Read the Python notes for the "why" (character, behavior rules). This file covers what's specific to Avalonia.

> Shared UI rules (no notes in the UI, `label | control` settings rows, hide what doesn't apply, alignment scale,
> scrolling): `../../UI_RULES.md`. Not yet ported from the Python template: the hover `(i)` tip and the
> `Form` row pattern. Add them to `Dave.axaml` when an app needs them.

> Status: **implemented**. `DaveTemplate/` builds on .NET 9 with Avalonia 12 and was checked on Linux with
> `--snapshot` (dark, light, Settings window, armed trash, settings-button toggle) and a scratch table test.

## 0. Template layout and how to start
```
DaveTemplate/
├── DaveTemplate.csproj      Avalonia 12, Fluent base theme, DataGrid
├── App.axaml(.cs)           merges Colors.axaml, then FluentTheme + DataGrid theme + Dave.axaml
├── MainWindow.axaml(.cs)    shell + Logbook sample      ← edit AppName / AppTitle here
├── Styles/
│   ├── Colors.axaml         tokens: Dark and Light ThemeDictionaries (same keys), plus Fluent overrides
│   └── Dave.axaml           every control style (don't edit per app)
├── Theme/DaveTheme.cs       IconConverter, ThemeManager (theme + zoom), Settings (JSON),
│                            WindowToggle, Ui helpers, FormWindow (+ FormWindow.Ask)
├── Data/Logbook.cs          sample data (replace)
├── Dev/Snapshot.cs          `--snapshot <dir>`: throwaway data, PNGs of dark/light/Settings, then exits
├── Icons/*.png              Lucide masks, stroke 1.25 (ISC, Icons/LICENSE)
└── icon.png                 window icon
```
1. Copy `DaveTemplate/`, rename the project and namespace, and set **`AppName` (unique; it's the data
   folder name)** and `AppTitle`.
2. Replace the Logbook parts: `Data/`, the content panel, toolbar context controls, and settings sections.
3. Run `dotnet run`. For a visual check, run `dotnet run -- --snapshot /tmp/shots`.
4. To install it and build the Linux/Windows downloads, follow [`../PACKAGING.md`](../PACKAGING.md).

Data folder: `~/.local/share/<AppName>` on Linux (or `$XDG_DATA_HOME`), `%APPDATA%\<AppName>` on Windows,
the same place the Python template uses.

## 0a. The layout is an example, not a rule
The Logbook frame (sidebar list with search on top, content panel, toolbar, input box at the bottom)
is **one** layout that suits list-plus-content apps like LULIM. **Don't force a new app into it.**
What makes an app "Dave" is the **look and behavior**, not that frame:

**Keep (always):** the color tokens and both themes · floating rounded panels with a 1px stroke on the window
color, 10px gutter · flat icon buttons with tooltips · neutral buttons and color only for meaning ·
quiet dropdowns and borderless fields · toolbar notes for feedback · two-click delete ·
toggling window buttons · remembered settings · the standard shortcuts that apply.

**Choose per app (whatever fits the job):**
- **Panels:** any number and arrangement. Pick a sidebar or none, one big panel, a 2×2 grid, or a split view.
- **Input box:** only if the app is "type and submit" (chat, log, command). Otherwise leave it out.
- **Sidebar:** a list of items (with search and trash) **or** page navigation (rows that open
  pages, with no trash), or none at all.
- **Toolbar:** top or bottom, or several small ones. Keep the order of groups: navigation | note | context | app.
- **Pages:** several screens are fine. Swap the content panel(s) the way the Corporate Dystopia templates swap pages.
- **Tabs:** underline tabs only (see `../Corporate-Dystopia/DESIGN_NOTES.md`), never Fluent's default tab look.
- **Any element from the other templates** (Corporate Dystopia: forms with field labels, tables with striped
  rows and tags, KPI/stat tiles, charts, progress, master/detail, dialogs) can be used. Build it from
  Dave tokens and components: `panel` instead of `card`, `Hover` for stripes and selection, neutral
  `Button`, `muted` labels, and brand-free charts using `Syn*` and `Link`/`Success`/`Error` colors.

When an app needs an element that isn't in `Dave.axaml`/`DaveTheme.cs` yet, add it there (not in the
app) so the next project gets it too, and note it in the changelog.

## 1. Tokens → resource keys (values identical to `dave_theme.py`)
`window`→`WindowBrush`, `surface`→`SurfaceBrush`, `panel_border`→`PanelBorderBrush`, `text`→`TextBrush`, `text_strong`→`TextStrongBrush`,
`muted`→`MutedBrush`, `hover`→`HoverBrush`, `button`/`button_hover`→`ButtonBrush`/`ButtonHoverBrush`,
`rule`→`RuleBrush`, `error`→`ErrorBrush`, `link`→`LinkBrush`, `success`→`SuccessBrush`,
`bubble`/`bubble_text`, `scrollbar`/`scrollbar_hover`, `code_*`, `syn_*` → same names in PascalCase + `Brush`.
Always use `{DynamicResource ...}` so light/dark switching works.

Text sizes are resources too: `BodyFontSize` (13), `SmallFontSize` (body − 2), `HeadingFontSize` (body + 4).
`ThemeManager.SetFontSize()` changes all three (Ctrl +/−/0).

## 2. Cheat-sheet
| Need | AXAML / C# |
|------|-----------|
| Panel | `<Border Classes="panel">` (10px margins between panels) |
| Icon button | `<Button Classes="icon" Tag="settings" ToolTip.Tip="Settings (Ctrl+,)" />` |
| Row icon (trash) | `Classes="icon row" Tag="trash-2"`. Arm it: `btn.Classes.Add("danger")` |
| Swap an icon | `button.Tag = "moon"` (the icon color = the button's `Foreground`) |
| Toolbar divider | `<Border Classes="divider" />` |
| Filled button | `<Button Content="Save" />` (neutral); red text: `Classes="danger"` |
| Text link | `<Button Classes="link" Content="Copy" />` (muted: `Classes="link muted"`) |
| Search/short field | `<TextBox PlaceholderText="Search" />` |
| Input box | `<TextBox Classes="area" />` |
| Quiet dropdown | `<ComboBox>` |
| Table | `<DataGrid>` inside a `panel`: read-only, striped, no grid lines. Hide it while empty |
| Number column | `CellStyleClasses="number"` on the column, header `<TextBlock Classes="number" Text="Count" />` |
| Text | `<TextBlock Classes="heading">`; also `section`, `body`, `strong`, `muted`, `note` |
| Toolbar note | `Note("Saved")` / `Note("Open a log first", "ErrorBrush")`, which clears after 3s |
| Settings window | `new FormWindow("Settings", values => ...)` → `Section`, `Field(label, control, note)`, `Menu/Slider/Check/Text`, `Finish()` |
| Window button | `WindowToggle.Toggle(this, "settings", BuildSettings)`: a second click closes it and never stacks copies |
| Confirm | `await FormWindow.Ask(owner, "Delete entry?", "...", "Delete", danger: true)` |
| Settings file | `new Settings(AppName)` → `Get("key", fallback)` / `Set("key", value)` (saves at once) |
| Theme / zoom | `ThemeManager.Apply(dark)`, `ThemeManager.SetFontSize(size)` |

## 3. Avalonia-specific notes
- **Fluent is only the base.** Every control the template uses is restyled in `Dave.axaml`. Fluent's own
  colour keys (accent, text box, tooltip, menu, DataGrid) are pointed at Dave tokens in `Colors.axaml`,
  so no system blue shows anywhere.
- **Slider and ScrollBar are ControlThemes**, not styles: Fluent sets their templates in nested
  `^:horizontal` styles that a plain style can't override.
- **Icons are opacity masks.** A rectangle filled with the button's `Foreground` and the PNG as its
  mask, so icons follow the theme with no code. They replace the Segoe icon font (Windows-only).
- **Scrollbars** are slim and hide when not needed.
- **Tables** (`DataGrid`, from the `Avalonia.Controls.DataGrid` package) step up through the neutral tokens:
  stripes `Hover`, mouse-over `Rule`, selected `Button`, with `TextStrong` text. Ctrl+C copies the selected rows with the header.
- **Dialogs and file pickers are async**: `FormWindow.Ask` returns `Task<bool>`; export uses `StorageProvider`.
- **Two-click delete** uses a `DispatcherTimer` to disarm after 3s, just like Python.

## 4. Gotchas
- **Unique `AppName` per app.** The Python and C# templates once shared a data folder with different JSON
  shapes, so one would have wiped the other's data. This template uses `DaveTemplateAvalonia`.
- **Wire list events before loading data**, or the first selection is missed. Set `SelectedItem = null`
  before swapping a list's `ItemsSource`.
- **Snapshot:** popups (dropdown lists, tooltips, menus) are separate windows and are not captured.
  List rows don't exist right after `ItemsSource` changes; interact with them in a later step.

## Changelog
- **v0.3** (2026-12-11): ported from WPF to Avalonia (WPF removed). Runs on Linux. Data folder follows the
  platform (XDG on Linux). Panels and text areas carry the 1px `PanelBorderBrush` stroke from LULIM.
- **v0.2** (2026-11-03): tables (`DataGrid` styles, number columns). Agreed in CSVinator.
- **v0.1.1** (2026-10-16): §0a: the layout is an example, not a fixed frame.
- **v0.1** (2026-10-16): port of Python Dave-Standard v0.1.1: theme, styles, FormWindow,
  WindowToggle, Logbook sample, snapshot tool.
