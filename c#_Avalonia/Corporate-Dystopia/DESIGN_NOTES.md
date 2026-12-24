# C# Avalonia / Corporate Dystopia: Design Notes (v0.4.1)

Rules for desktop tools in the **Corporate Dystopia** look: gray header, blue actions, white cards on a
grey canvas, pill buttons. This is the Avalonia counterpart of `python_customtkinter/Corporate-Dystopia`.
It runs on Linux, Windows and macOS. **Token names and values must stay identical between the two**, so
apps look like one family whatever they're built in.

> Status: **implemented**. `CorporateDystopiaTemplate/` is a runnable .NET 9 / Avalonia 12 app. It builds, and every
> page was checked in light and dark mode on Linux with `--snapshot`.

## 0. Template layout and how to start
```
CorporateDystopiaTemplate/
├── CorporateDystopiaTemplate.csproj   Avalonia 12, Fluent base theme, DataGrid
├── App.axaml(.cs)           merges Colors + Brand, then FluentTheme + DataGrid theme + CorporateDystopia
├── MainWindow.axaml(.cs)    shell: header, top nav, side nav, page host, status bar, launcher
│                            ← edit AppName / AppTagline / ShowLauncher / Sections here
├── Styles/
│   ├── Colors.axaml         theme tokens: Light and Dark ThemeDictionaries (same keys), plus Fluent overrides
│   ├── Brand.axaml          brand palette + glass brushes (fixed)
│   └── CorporateDystopia.axaml        every control style (do not edit per app)
├── Theme/ThemeHelpers.cs    Icons (names + loader), Icon control, PillCornerConverter, TagKind, ThemeManager
├── Pages/                   Dashboard, Form, Table, Directory (master/detail), Settings
├── Views/ConfirmDialog      await ConfirmDialog.Ask(title, msg, "Delete", danger: true)
├── Data/SampleData.cs       in-memory sample data (replace with EF Core)
├── Dev/Snapshot.cs          `--snapshot <dir>` renders every page to PNG, then exits
├── Assets/Images/hero.png   launcher background
└── Icons/*.png              Lucide masks, stroke 1.25 (ISC, Icons/LICENSE)
```
1. Copy `CorporateDystopiaTemplate/`, rename the project and namespace, and set `AppName` / `AppTagline`.
2. Edit `Sections` in `MainWindow.axaml.cs`. Each page is a `UserControl` (implement `IPage` to refresh on show).
3. Edit the launcher tiles in `MainWindow.axaml`. `Tag` is the section key. Set `ShowLauncher = false` to skip the launcher.
4. Run `dotnet run`. For a visual check, run `dotnet run -- --snapshot /tmp/shots`.
5. To install it and build the Linux/Windows downloads, follow [`../PACKAGING.md`](../PACKAGING.md).

Usage cheat-sheet:
| Need | AXAML / C# |
|------|------|
| Primary button | `<Button Content="Save" />` |
| Secondary / tertiary / delete | `Classes="secondary"` / `tertiary` / `tertiary danger`; filled red confirm: `danger` |
| Field label with required mark | `<TextBlock Classes="label">Name<Run Classes="required" /></TextBlock>` |
| Placeholder / invalid | `PlaceholderText="Jane Doe"` / `box.Classes.Set("invalid", true)` (TextBox and ComboBox) |
| Multi-line | `<TextBox Classes="area" />` |
| Toggle switch | `<CheckBox Classes="toggle" Content="Active" />` |
| Card | `<Border Classes="card">` |
| Tag | `<Label Classes="tag success" Content="Done" />` (or bind `ui:TagKind.Kind`); success, warning, danger, info, primary |
| Tabs | `<TabControl>` (underline tabs are the only tab look) |
| Headings | `Classes="h1"` / `h2` / `h3` / `body` / `weak` / `meta` |
| Icon | `<ui:Icon Kind="bell" Size="18" />` (names in `Icons`) |
| Table | `<DataGrid>`: striped, no grid lines. Template cells set `Margin="12,0"` to line up with text cells |
| Feedback | `MainWindow.Shell.Status("Saved", "success")` (success, info, warning, or danger) |
| Navigate | `MainWindow.Shell.Go("records", "form")` |
| Theme | `ThemeManager.Apply(dark: true)` / `ThemeManager.Toggle()` |

Reference sources:
- Python sibling (v0.4): `../../python_customtkinter/Corporate-Dystopia/` (`corporate_dystopia_theme.py` is the token source of truth)

## 1. Stack
- .NET 9 (`net9.0`), Avalonia 12 with the Fluent theme as a base, `Avalonia.Controls.DataGrid`,
  `Nullable` + `ImplicitUsings` enabled
- EF Core + SQLite for local data
- Theme lives in `Styles/`, merged in `App.axaml`. Dark mode is the `Dark` ThemeDictionary in `Colors.axaml`.

## 2. Color tokens → resource keys
Use `{DynamicResource ...}` for anything that should follow a light/dark switch.
Use `StaticResource` only for brand-fixed colors.

| XAML key (Brush) | Python token | Light | Dark | Use |
|------------------|--------------|-------|------|-----|
| `CanvasBrush` | `canvas` | #F0F1F2 | #131414 | Window background |
| `BaseBrush` | `base` | #FFFFFF | #1B1E1F | Cards, side nav, inputs, dialogs |
| `HeaderBrush` | `header` | #232323 | #222526 | Top header bar |
| `StripeBrush` | `stripe` | #F8F8F9 | #282B2D | Zebra rows |
| `TextBrush` | `text` | #1B1E1F | #FFFFFF | Body text |
| `TextWeakBrush` | `text_weak` | #4C5356 | #DFE2E6 | Secondary text |
| `TextWeakerBrush` | `text_weaker` | #636A6D | #A8ADB3 | Labels, meta |
| `TextWeakestBrush` | `text_weakest` | #A8ADB3 | #7A8084 | Placeholders |
| `TextInverseBrush` | `text_inverse` | #FFFFFF | #FFFFFF | On header and filled buttons |
| `LineBrush` | `line` | #DFE2E6 | #34393B | Dividers, card borders |
| `LineStrongBrush` | `line_strong` | #636A6D | #A8ADB3 | Input borders |
| `PrimaryBrush` | `primary` | #003C80 | #6E9CD0 | Buttons, links, active state |
| `PrimaryHoverBrush` | `primary_hover` | #002D60 | #318CF3 | Hover |
| `PrimaryPressedBrush` | `primary_pressed` | #002249 | #2C84EA | Pressed |
| `PrimarySubtleBrush` | `primary_subtle` | #EDF1F6 | #253242 | Hover and selected rows |
| `DisabledBrush` | `disabled` | #A8ADB3 | #7A8084 | Disabled fill and text |
| `SuccessBrush` / `SuccessWeakBrush` | `success` / `_weak` | #0A7A2D / #DBF0DE | #42B85A / #233A27 | Feedback |
| `WarningBrush` / `WarningWeakBrush` | `warning` / `_weak` | #B75E00 / #F9E6CB | #FDB453 / #433A2B | Feedback |
| `DangerBrush` / `DangerWeakBrush` | `danger` / `_weak` | #D01628 / #FFDBDB | #F2595A / #432627 | Errors, delete |
| `InfoBrush` / `InfoWeakBrush` | `info` / `_weak` | #1477BD / #CCE6F9 | #489EDB / #21323E | Info banners |

**Brand palette (fixed, `StaticResource`)**. Use it only for charts,
accent strips and illustrations:

```xml
<!-- Neutrals (gray) -->
<Color x:Key="BrandEerieBlack">#232323</Color>   <Color x:Key="BrandMineShaft">#383838</Color>
<Color x:Key="BrandBoulder">#797979</Color>  <Color x:Key="BrandQuickSilver">#A6A6A6</Color>
<Color x:Key="BrandAlto">#D2D2D2</Color>      <Color x:Key="BrandMercury">#E8E8E8</Color>
<!-- Blue ramp -->
<Color x:Key="BrandCongressBlue">#00418C</Color>       <Color x:Key="BrandAzure">#3367A3</Color>
<Color x:Key="BrandCeruleanFrost">#668DBA</Color>  <Color x:Key="BrandPoloBlue">#99B3D1</Color>
<Color x:Key="BrandPeriwinkle">#CCD9E8</Color> <Color x:Key="BrandCatskillWhite">#E5ECF3</Color>
<!-- Accents -->
<Color x:Key="BrandTerracotta">#E67364</Color> <Color x:Key="BrandYellowOrange">#FAAA3B</Color>
<Color x:Key="BrandCorvette">#FAD2AA</Color>   <Color x:Key="BrandCornflower">#8CBDE6</Color>
<Color x:Key="BrandViola">#C882BE</Color>      <Color x:Key="BrandSoap">#DCCDF0</Color>
<!-- Signal -->
<Color x:Key="BrandMonza">#DA0B1E</Color>      <Color x:Key="BrandLightningYellow">#FCCD22</Color>
<Color x:Key="BrandApple">#63A844</Color>      <Color x:Key="BrandLime">#C1FE06</Color>
```
Chart series order: Congress Blue, Yellow Orange, Cornflower, Terracotta, Viola, Boulder, Cerulean Frost,
Apple, Corvette, Soap.

## 3. Type, spacing, shape (same numbers as Python)
- Font: Verdana (Windows, macOS), falling back to its Linux look-alike DejaVu Sans:
  `<FontFamily x:Key="AppFont">Verdana, DejaVu Sans, $Default</FontFamily>`.
- Icons are Lucide PNGs (`Icons/`, 96×96 white, stroke 1.25, ISC licence) drawn as opacity masks by `ui:Icon`, so they take
  any colour. They replace the Segoe Fluent icon font, which only exists on Windows.
- Sizes (≈ px at 100%): H1 28 Bold, H2 20 Bold, H3 16 Bold, Body 14,
  Label 12 Bold, Small 12, Brand 18 Bold. TextBlock classes: `h1`, `h2`, `h3`, `body`, `label`, `meta`.
- Spacing scale: 4 · 8 · 12 · 16 · 24 · 32 · 40. Card padding 32–40, section gap 40, field gap 16.
- Corners: inputs 4, cards and dialogs 8, buttons are pills (`CornerRadius` = Height/2, i.e. 18 at 36 high).
- Control height 36. Header 64. Side nav 260 wide, items 52 high.
- Strokes: inputs, cards, checkboxes 1px. **Outlined buttons and unselected radios 2px.**

## 4. Layout: the app shell
```
Header (#232323, 64): Product name ... Section Section Section | Home Bell Theme Help
Side nav (260, white): icon + label items with dividers; active = primary text + 2px primary left bar
Content: grey canvas, H1 heading row, white Cards
Status bar (optional): dot + message ... clock
```
- Top nav = sections; side nav = pages in the current section. This is one window with swapped
  content (a `ContentControl` bound to the current page/view).
- **Launcher** (optional) is a full-window home screen: grayscale hero photo with the
  `#40171717 → #B3171717` gradient overlay and 2×2 glass tiles with a 4px brand accent strip.
  Avalonia does real transparency, so `GlassFillBrush` (gray base, 55%) works natively.
- **Master/detail:** 300 left column (Add button, search, filter, list) with an edit Card on the right.
- Dialogs: `WindowStartupLocation=CenterOwner`, `CanResize=False`, `ShowInTaskbar=False`,
  Base background, buttons bottom-right.

## 5. Control styles (`Styles/CorporateDystopia.axaml`)
| Selector | Spec |
|----------|------|
| `Button` | Primary fill, white bold text, pill, hover → PrimaryHover |
| `Button.secondary` | Transparent, **2px Primary border**, Primary text, hover → PrimarySubtle |
| `Button.tertiary` (`.danger`) | Text only, Primary (or Danger for delete) |
| `Button.danger` | Danger fill, for destructive confirm only |
| `Button.icon` / `.icon.header` | 36×36 round, Lucide icon, quiet hover |
| `TextBox` | Base bg, 1px LineStrong, radius 4, **focus → Primary border**; `.invalid` → Danger border |
| `ComboBox` | Same field look, primary chevron (up while open), themed popup (Base bg, PrimarySubtle hover) |
| `CheckBox` | 20×20, radius 2, 1px LineStrong; checked = Primary fill + white check |
| `RadioButton` | 20×20, **2px LineStrong ring**; checked = Primary ring + dot |
| `CheckBox.toggle` | 40×22 pill track, inset white knob (3px); off LineStrong, on Primary |
| `Border.card` | Base bg, 1px Line, radius 8, padding 32 |
| `Label.tag.*` | Weak bg + strong text, radius 4, small font |
| `Border.notification.*` | Weak bg, icon, message, close button |
| `TabControl` | Underline tabs: text tabs, active = Primary text + 2px Primary underline |
| `RadioButton.topnav` / `.sidenav` | See shell spec |
| `DataGrid` | Bold header, 1px Line under header, Stripe rows, no grid lines |

Button order: secondary left, primary far right; Delete is a red tertiary button on the far left.

## 6. Avalonia gotchas (read before building or styling)
- **Fluent is only the base.** Fluent's own colour keys (accent, text box, tooltip, menu, DataGrid) are
  pointed at the theme tokens in `Colors.axaml`, so no system blue shows anywhere.
- **Use a ControlTheme, not a Style, when Fluent sets the template in a nested style** (`^:horizontal` on
  Slider, ScrollBar). The template's ComboBox, CheckBox, RadioButton, ProgressBar, TabControl and others are
  ControlThemes for the same reason.
- `StaticResource` is resolved once, so it won't follow a theme swap. Use `DynamicResource` for
  every themed brush. Brand colors can stay static.
- **Look resources up on `Application.Current`** when a page isn't attached to a window yet; `FindResource`
  on a detached control returns nothing.
- **`TabControl` scrolls the page** to the selected tab when it is shown again. The template sets
  `AutoScrollToSelectedItem=False`.
- **DataGrid cells:** text columns already indent 12, so the cell `Padding` is 0 and template cells
  set `Margin="12,0"`. Rows are striped with `DataGridRow:nth-child(2n)`.
- **Dialogs are async.** `ConfirmDialog.Ask` returns `Task<bool>`.
- **Don't name a control `Launcher`** in a window: it hides `TopLevel.Launcher`.
- **XML comments can't contain `--`.** ASCII-art diagrams in comments must use `=` for lines.
- **Re-entrant navigation.** Setting `IsChecked` on a nav RadioButton fires its handler.
  Guard with a flag (`_navigating`) or you navigate twice.
- **`const bool` config flags** trigger an unreachable-code warning (CS0162). Use `static readonly`.
- **Verify visually** with `--snapshot`. Popups (ComboBox lists, ToolTips) are separate windows and
  don't appear in snapshots, so check those by hand.
- A `#` in the folder path (`c#_Avalonia`) is fine for `dotnet build`.
- A custom ComboBox template must still show `DisplayMemberPath` / `ItemTemplate` in the closed box,
  and a TextBox's padding must not be applied twice.

## 7. Decisions (defaults chosen; change if wanted)
- Shell: single window (header + side nav) like the Python template, with the launcher as the home screen.
- Dark mode: included (`ThemeManager`), but light is the default.
- Code style: code-behind. MVVM (CommunityToolkit.Mvvm) can come later if apps grow.

## 8. Open items / next steps
- Checked only by snapshot: hover states, popups (ComboBox lists, tooltips), and real clicks through
  Save/validation and the Directory edit flow. Click through them by hand. Not yet built on Windows or macOS.
- No DatePicker style yet; dates are entered as MM/DD/YYYY text like the Python template.
- Optional: move Styles/ + Theme/ into a class library so apps reference it instead of copying it.

## Changelog
- **v0.4.1** (2026-12-11): fixes found porting the Meetings app: DataGrid headers no longer clipped by an empty
  sort-icon gap (`DataGridSortIconMinWidth` 0); disabled icon buttons show a gray icon, not a gray disc;
  ConfirmDialog messages wrap.
- **v0.4** (2026-12-11): renamed from GROUP-UI to Corporate Dystopia. Gray header and blue `primary`;
  brand palette rows 1–2 are a gray and a blue ramp; Verdana / DejaVu Sans; icons at stroke 1.25;
  grayscale launcher photo.
- **v0.3** (2026-12-11): ported from WPF to Avalonia (WPF removed). Runs on Linux. Lucide icons replace
  the Segoe icon font; underline tabs are the only tab look; tooltips and the ComboBox chevron are styled.
- **v0.2.1** (2026-10-22): ComboBox honors `DisplayMemberPath`; TextBox padding no longer applied twice.
- **v0.2** (2026-10-16): runnable template `CorporateDystopiaTemplate/`: full control styles, light/dark
  dictionaries, shell with launcher, five pages, ConfirmDialog, snapshot tool.
- **v0.1** (2026-10-16): notes started. Token mapping, brand palette XAML, control spec.
