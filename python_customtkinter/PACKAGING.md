# Python apps: packaging for pipx

How to package any app built from these templates, either theme, so it installs with one `pipx` command
and appears in the applications menu. LULIM (`~/dev/python/LULIM`) is the working example.

## 1. Folder layout

The app's code goes in a package folder named after the app. Nothing that the app needs at runtime may sit outside it.

```
myapp/                        the repository
├── pyproject.toml
├── README.md
├── LICENSE
├── main.py                   optional: `./main.py` runs from source
└── myapp/                    the package
    ├── __init__.py           __version__ = "1.0.0"
    ├── __main__.py           the `myapp` command (section 3)
    ├── app.py                was template_app.py
    ├── dave_theme.py         or corporate_dystopia_theme.py, unchanged
    ├── desktop.py            menu entry (section 4)
    └── icons/ + icon.png     Dave-Standard (Corporate Dystopia: assets/)
```

- Imports inside the package are relative: `from . import dave_theme as ui`, `from .dave_theme import C, GUTTER`.
- Both themes find their icons next to their own file (`Path(__file__)`), so the icon folders only need to be
  in the package.
- User data never goes in the package. pipx replaces the package on every upgrade. Use the theme's XDG data folder
  (`~/.local/share/<APP_NAME>`).

## 2. `pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "myapp"
dynamic = ["version"]                      # from myapp/__init__.py
description = "One line about the app"
readme = "README.md"
license = { text = "MIT" }
requires-python = ">=3.10"
dependencies = ["customtkinter>=6.0", "Pillow>=11"]

[project.scripts]
myapp = "myapp.__main__:main"

[tool.setuptools.dynamic]
version = { attr = "myapp.__version__" }

[tool.setuptools.packages.find]
include = ["myapp*"]

[tool.setuptools.package-data]
myapp = ["icon.png", "icons/*"]            # Corporate Dystopia: ["assets/*", "assets/icons/*"]
```

Without `package-data`, the installed app has no icons. Add other libraries the app imports to `dependencies`.

## 3. `__main__.py`

```python
"""Start MyApp: `myapp`, or `python3 -m myapp` from the source folder."""
import argparse

from . import __version__


def main() -> None:
    ap = argparse.ArgumentParser(prog="myapp")
    ap.add_argument("--install-menu", action="store_true", help="add the applications-menu entry and icon")
    ap.add_argument("--uninstall-menu", action="store_true", help="remove the applications-menu entry and icon")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = ap.parse_args()

    if args.install_menu or args.uninstall_menu:
        from . import desktop
        desktop.install_menu() if args.install_menu else desktop.uninstall_menu()
        return

    from .app import App
    App().mainloop()


if __name__ == "__main__":
    main()
```

## 4. `desktop.py`: the menu entry

pipx installs the command but no menu entry, so the app writes its own `.desktop` file and icon under
`~/.local/share` (per user, no admin). Copy `lulim/desktop.py` from LULIM and change:

- `APP_ID`: the command name (`myapp`).
- `ASSETS`: the folder holding `icon.png` (Dave-Standard: the package folder itself).
- `Name=` and `Comment=` in the `.desktop` text.
- The `-m lulim` fallback in `_command()` and the message in `uninstall_menu()`.

## 5. README install section

Put these in the app's README, with the real names:

1. On Fedora, Tk is a separate package: `sudo dnf install python3-tkinter`
2. Install: `pipx install git+https://github.com/<user>/<repo>.git`
3. Add the menu entry: `myapp --install-menu`. **MyApp** then appears in the applications menu.

- **Update:** `pipx upgrade myapp`
- **Uninstall:** `myapp --uninstall-menu`, then `pipx uninstall myapp`. Data in `~/.local/share/<APP_NAME>/` is kept.

## 6. On the dev machine: `~/dev/python/install.sh`

The dev machine installs from the project folder, not from GitHub, so no push is needed.

- **Dev:** `~/dev/python/MyApp`. Edits there do not change the installed app.
- **Installed:** pipx's copy in `~/.local/share/pipx/venvs/myapp`. It changes only when you run the script again.
- Both use the same data folder.

1. Close MyApp.
2. `~/dev/python/install.sh MyApp` (the folder name; `--all` does every folder with a `pyproject.toml`).

Expect `Installed myapp <version>`. It runs `pipx install --force` on the folder with every optional extra in
`pyproject.toml`, runs `myapp --install-menu` if the app has it, and says when a systemd service of the same
name needs `sudo systemctl restart <name>`. Nothing per project to set up.

## 7. Before a release

1. Bump `__version__` in `myapp/__init__.py`.
2. Run `~/dev/python/install.sh MyApp`. It should print the new version.
3. Start `myapp` and check that the icons show. Missing icons mean `package-data` is wrong.
