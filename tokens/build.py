"""Writes the color tokens from tokens/<theme>.json into each stack's theme file.

The JSON files are the one place colors are defined. Each theme file has marked regions that this script
rewrites; everything outside them is hand-written and left alone:
    Python:  # generated:<what> ... # /generated     (C = {...}, PALETTE = {...})
    AXAML:   <!-- generated:<what> --> ... <!-- /generated -->

Run after editing a JSON file:  python3 tokens/build.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

THEMES = {
    "dave-standard": {
        "python": "python_customtkinter/Dave-Standard/dave_theme.py",
        "colors_axaml": "c#_Avalonia/Dave-Standard/DaveTemplate/Styles/Colors.axaml",
    },
    "corporate-dystopia": {
        "python": "python_customtkinter/Corporate-Dystopia/corporate_dystopia_theme.py",
        "colors_axaml": "c#_Avalonia/Corporate-Dystopia/CorporateDystopiaTemplate/Styles/Colors.axaml",
        "palette_axaml": "c#_Avalonia/Corporate-Dystopia/CorporateDystopiaTemplate/Styles/Palette.axaml",
    },
}


def pascal(name: str) -> str:
    return "".join(part.capitalize() for part in name.split("_"))


def replace(text: str, what: str, lines: list[str], python: bool) -> str:
    """Replaces the body of the marked region <what>, keeping the markers and their indentation."""
    begin, end = (f"# generated:{what}", "# /generated") if python else (f"<!-- generated:{what} -->", "<!-- /generated -->")
    pattern = re.compile(rf"^([ \t]*){re.escape(begin)}\n.*?^[ \t]*{re.escape(end)}$", re.S | re.M)
    m = pattern.search(text)
    if not m:
        raise SystemExit(f"Marker '{begin}' not found")
    indent = m.group(1)
    body = "\n".join(indent + line if line else "" for line in lines)
    return text[:m.start()] + f"{indent}{begin}\n{body}\n{indent}{end}" + text[m.end():]


def python_dict(name: str, groups: dict, pair: bool) -> list[str]:
    lines = [f"{name} = {{"]
    for label, tokens in groups.items():
        if label:
            lines.append(f"    # {label}")
        for key, t in tokens.items():
            value = f'("{t["light"]}", "{t["dark"]}")' if pair else f'"{t["value"]}"'
            entry = f'    "{key}": {value},'
            lines.append(f"{entry:<44} # {t['use']}" if t.get("use") else entry)
    return lines + ["}"]


def axaml_brushes(groups: dict, mode: str, extra: dict) -> list[str]:
    lines = []
    for label, tokens in groups.items():
        if label:
            lines.append(f"<!-- {label} -->")
        for key, t in tokens.items():
            lines.append(f'<SolidColorBrush x:Key="{pascal(key)}Brush" Color="{t[mode].upper()}" />')
    flat = {k: t for g in groups.values() for k, t in g.items()}
    for res_key, token in extra.items():
        lines.append(f'<Color x:Key="{res_key}">{flat[token][mode].upper()}</Color>')
    return lines


def axaml_palette(groups: dict) -> list[str]:
    lines = []
    for label, tokens in groups.items():
        if label:
            lines.append(f"<!-- {label} -->")
        for key, t in tokens.items():
            lines.append(f'<Color x:Key="{pascal(key)}">{t["value"].upper()}</Color>')
    for tokens in groups.values():
        for key in tokens:
            lines.append(f'<SolidColorBrush x:Key="{pascal(key)}Brush" Color="{{StaticResource {pascal(key)}}}" />')
    return lines


def write(rel: str, edit) -> None:
    path = ROOT / rel
    old = path.read_text()
    new = edit(old)
    if new != old:
        path.write_text(new)
        print(f"updated {rel}")
    else:
        print(f"unchanged {rel}")


def main() -> None:
    for theme, files in THEMES.items():
        tokens = json.loads((ROOT / "tokens" / f"{theme}.json").read_text())
        colors, palette = tokens["colors"], tokens.get("palette")
        extra = tokens.get("axaml_colors", {})

        def py(text):
            text = replace(text, "colors", python_dict("C", colors, pair=True), python=True)
            if palette:
                text = replace(text, "palette", python_dict("PALETTE", palette, pair=False), python=True)
            return text
        write(files["python"], py)

        def ax(text):
            for mode in ("light", "dark"):
                text = replace(text, mode, axaml_brushes(colors, mode, extra), python=False)
            return text
        write(files["colors_axaml"], ax)

        if palette:
            write(files["palette_axaml"], lambda text: replace(text, "palette", axaml_palette(palette), python=False))


if __name__ == "__main__":
    main()
