# Design Requirements: UI Templates

Reusable UI templates and design rules, organized by **stack**, then by **theme**.
Everything runs on Linux, Windows and macOS:

```
Design_Requirements/
├── tokens/                   the color tokens (one JSON per theme) and build.py
├── web/Corporate-Dystopia/   the same look as CSS, for PX5: open the .cssgen in CSS Generator, styles.css is its export
├── python_customtkinter/
│   ├── PACKAGING.md          pipx install, menu entry and install.sh, for apps in either theme
│   ├── Corporate-Dystopia/   work-tool look: gray header, blue actions, white cards
│   └── Dave-Standard/        personal standard for side projects (LULIM look)
└── c#_Avalonia/
    ├── PACKAGING.md          install.sh and the Linux/Windows downloads, for apps in either theme
    ├── Corporate-Dystopia/   same look in C# (CorporateDystopiaTemplate project)
    └── Dave-Standard/        personal look for C# (DaveTemplate project)
```

**Colors have one source:** `tokens/dave-standard.json` and `tokens/corporate-dystopia.json`. Each token has a
light and a dark value (the Corporate Dystopia palette has one fixed value). To change or add a color:
1. Edit the theme's JSON file.
2. Run `python3 tokens/build.py`. Expect one `updated <file>` line per theme file it changed.

It rewrites only the marked regions (`# generated:...` in Python, `<!-- generated:... -->` in AXAML) of
`dave_theme.py`, `corporate_dystopia_theme.py` and each template's `Colors.axaml` / `Palette.axaml`. Python names stay
snake_case (`panel_border`); C# gets PascalCase plus `Brush` (`PanelBorderBrush`). Apps keep their own copies of the
theme files: copy the regenerated files into an app to update it.

**Start with [`UI_RULES.md`](UI_RULES.md)**: short layout, text, settings, alignment and scrolling rules that apply
to every Dave-Standard app (Python and C#). Simple and uncluttered comes first.

Each theme folder holds a `DESIGN_NOTES.md` (rules) and, once built, a theme module and a
runnable template. Token names and values match across stacks within a theme.

The sample apps show the look. **Their page layout is an example, not a requirement.** New apps
pick the layout and elements they need (see each theme's notes).

## How to use in an initial prompt

Python, Corporate Dystopia:
> Build `<app description>`. Follow the design system in
> `Design_Requirements/python_customtkinter/Corporate-Dystopia/`: read `DESIGN_NOTES.md`,
> copy `corporate_dystopia_theme.py` and `assets/` unchanged, and use `template_app.py` as the starting point.

Python, personal side project (Dave-Standard):
> Build `<app description>`. Follow `Design_Requirements/python_customtkinter/Dave-Standard/`:
> read `Design_Requirements/UI_RULES.md` and `DESIGN_NOTES.md`, copy `dave_theme.py`, `icons/` and `icon.png` unchanged, and start from `template_app.py`.

C# Avalonia, personal side project (Dave-Standard):
> Build `<app description>` in Avalonia (.NET 9). Follow `Design_Requirements/c#_Avalonia/Dave-Standard/`: read
> `DESIGN_NOTES.md` and start from a copy of `DaveTemplate/`. Keep `Styles/` and `Theme/` unchanged, and give it a unique `AppName`.

C# Avalonia, Corporate Dystopia:
> Build `<app description>` in Avalonia (.NET 9). Follow `Design_Requirements/c#_Avalonia/Corporate-Dystopia/`: read
> `DESIGN_NOTES.md` and start from a copy of `CorporateDystopiaTemplate/`. Keep `Styles/` and `Theme/` unchanged.

## Status

| Stack | Corporate Dystopia | Dave-Standard |
|-------|----------|---------------|
| `python_customtkinter` | v0.4, implemented | v0.2, implemented (from LULIM) |
| `c#_Avalonia` | v0.4, implemented (`CorporateDystopiaTemplate/`) | v0.3, implemented (`DaveTemplate/`) |

## Corporate Dystopia palette
- Palette: gray ramp (#232323), blue ramp (#00418C), and accents (`PALETTE` in `corporate_dystopia_theme.py`)

## Adding a new stack or theme
1. Create `<language>_<framework>/<THEME>/` with a `DESIGN_NOTES.md` and, when built, a runnable template.
2. Reuse the token names (`canvas`, `base`, `header`, `primary`…) and their values from the
   theme's existing implementation, so the rules carry over.
