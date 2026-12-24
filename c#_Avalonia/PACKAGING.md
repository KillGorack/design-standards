# C# apps: install and downloads

How any app built from these templates, either theme, is installed on the dev machine and packaged for
download. One shared script does it for every C# app: `~/dev/csharp/install.sh`.

## Dev and installed are separate
- **Dev:** the project folder (`dotnet run`). Edits there do not change the installed app.
- **Installed:** a self-contained copy in `~/.local/opt/<app>`. It changes only when you run `install.sh` again.
- Both use the same data folder (the theme's XDG / `%APPDATA%` folder). Never put data next to the program:
  each install replaces the program folder.

## 1. Add `app.conf` to the project folder

The folder directly under `~/dev/csharp/` (e.g. `~/dev/csharp/MyApp/app.conf`). Paths are relative to it.

```sh
# Settings for ~/dev/csharp/install.sh and the installers in _packaging/ (sh syntax). Paths are relative to this folder.
APP_ID=myapp                       # lowercase, no spaces: program folder, command, menu entry, download name
APP_TITLE="My App"                 # name in the menu and the Start menu
APP_COMMENT="One line about the app"   # no ' or & (used in the Windows shortcut)
CATEGORIES="Office;"               # freedesktop menu category
CSPROJ=MyApp.csproj                # the project to publish
EXE=MyApp                          # the program it produces (the assembly name)
ICON=icon.png                      # the menu icon: the same PNG as the window Icon
ICON_SIZE=128                      # its pixel size (square)
DATA_NOTE="~/.local/share/MyApp"   # where the app keeps data (shown by uninstall.sh); "" if none
```

The `.csproj` needs a `<Version>`. That is the version of the install and the downloads.

## 2. Install or update
1. Close the app.
2. `~/dev/csharp/install.sh MyApp` (the folder name; `--all` does every folder with an `app.conf`).

Expect `Installed My App to /home/dave/.local/opt/myapp`, then the two download names. It:
- builds `~/dev/csharp/_binaries/<app>-<version>-linux-x86_64.tar.gz` and `<app>-<version>-win-x64.zip`
  (self-contained: .NET included, nothing else to install);
- installs the Linux one here: `~/.local/opt/<app>`, the `<app>` command in `~/.local/bin`, the icon and the
  menu entry (`~/.local/share/applications/<app>.desktop`, `StartupWMClass` = the assembly name).

## 3. The downloads (for the website)
Bump `<Version>` before building a release, or the same file names are overwritten.

- **Linux:** unpack the `.tar.gz`, run `./install.sh` (per user, no sudo). `./uninstall.sh` removes it; data is kept.
- **Windows:** unzip, run `install.cmd`: copies the app to `%LOCALAPPDATA%\Programs\<app>` and adds a Start menu
  shortcut. The `.exe` gets its icon from `ICON` (converted to `.ico` at build time). `uninstall.cmd` removes it.
  The `.exe` is unsigned, so SmartScreen may warn on first start.

The installers live in `~/dev/csharp/_packaging/` (shared by every app; the Windows ones are filled in from
`app.conf` at build time). Change them there, never per project.

## 4. README install section
Personal apps:
1. Close MyApp.
2. `~/dev/csharp/install.sh MyApp`

Apps you hand out: the Linux and Windows steps from section 3, with the real file names.
