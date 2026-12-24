"""
Dave-Standard App Template  —  v0.1  (LULIM look)
================================================
Starting point for personal side projects. Mirrors LULIM's layout:

    +-----------+-------------------------------------------------+
    | [search]  |  content panel (scrolls)                        |
    |  item   🗑 |                                                 |
    |  item   🗑 |                                                 |
    |  item   🗑 +-------------------------------------------------+
    |           | [≡][✎] |        status note   [ dropdown ][📜]|[⚙][☀] |  toolbar
    |  sidebar  +-------------------------------------------------+
    |           |  input box (Enter = add, Shift+Enter = newline)  |
    +-----------+-------------------------------------------------+
    Panels float on the window color with a 10px gutter. No header, no status bar.

This frame is ONE example layout (list + content + input). New apps may use any panel
arrangement, pages, or elements from the other templates. See DESIGN_NOTES.md section 4a.

Sample app: a "Logbook". Logs in the sidebar, timestamped entries in the content panel.
Replace the Logbook bits with your app; keep the shell, shortcuts and theme handling.

Run:  python template_app.py     (needs customtkinter, pillow)
"""

import json
from datetime import datetime

import customtkinter as ctk

import dave_theme as ui
from dave_theme import C, GUTTER

APP_NAME = "DaveTemplate"           # also the data folder name (~/.local/share/DaveTemplate on Linux)
APP_TITLE = "Logbook"
DATA_FILE = ui.app_dir(APP_NAME) / "logs.json"


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.settings = ui.Settings(APP_NAME)
        self.font_size = self.settings.get("font_size", ui.FONT_SIZE)
        self.title(APP_TITLE)
        self.geometry(self.settings.get("geometry", "1000x620"))
        self.minsize(720, 420)
        self.configure(fg_color=C["window"])
        try:
            import tkinter as tk
            self._icon = tk.PhotoImage(file=ui.HERE / "icon.png")
            self.iconphoto(True, self._icon)
        except Exception:
            pass

        self.logs = self.load_logs()
        self.current = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ---- sidebar: searchable list with two-click delete
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color="transparent")
        self.sidebar.grid(row=0, column=0, rowspan=3, sticky="ns")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(0, weight=1)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.list = ui.ItemList(
            self.sidebar, title=lambda log: log["title"], on_open=self.open_log,
            on_delete=self.delete_log, menu_items=self.log_menu, placeholder="Search logs",
            matches=lambda log, words: all(
                w in (log["title"] + " " + " ".join(e["text"] for e in log["entries"])).lower()
                for w in words),
            empty_text="No logs yet. Ctrl+N starts one.")
        self.list.grid(row=0, column=0, sticky="nsew", padx=(GUTTER, 0), pady=GUTTER)
        if self.settings.get("sidebar_hidden"):
            self.sidebar.grid_remove()

        # ---- content panel
        self.content = ctk.CTkScrollableFrame(self, fg_color=C["surface"], corner_radius=ui.RADIUS,
                                              border_width=1, border_color=C["panel_border"],
                                              scrollbar_button_color=C["scrollbar"],
                                              scrollbar_button_hover_color=C["scrollbar_hover"])
        self.content.grid(row=0, column=1, sticky="nsew", padx=GUTTER, pady=(GUTTER, 0))
        self.content.grid_columnconfigure(0, weight=1)
        ui.autohide_scrollbar(self.content)
        self.content.bind("<Configure>", lambda _e: self.after_idle(self.rewrap), add="+")   # never replace CTk's binding

        # ---- toolbar:  sidebar, new | (status) | sort, description | settings, theme
        bar = self.bar = ui.Toolbar(self)
        bar.grid(row=1, column=1, sticky="ew", padx=GUTTER, pady=GUTTER)
        bar.add(ui.icon_button(bar, "panel-left", self.toggle_sidebar,
                               lambda: "Show logs (Ctrl+B)" if not self.sidebar.winfo_ismapped()
                               else "Hide logs (Ctrl+B)"))
        bar.add(ui.icon_button(bar, "square-pen", self.new_log, "New log (Ctrl+N)"))
        bar.stretch()
        self.sort = ui.quiet_select(bar, ["Newest first", "Oldest first"], self.set_sort, width=150)
        self.sort.set(self.settings.get("sort", "Newest first"))
        bar.add(self.sort)
        bar.add(ui.icon_button(bar, "scroll-text", self.edit_description, "Log description"))
        bar.divider()
        bar.add(ui.icon_button(bar, "settings", self.open_settings, "Settings (Ctrl+,)"))
        self.theme_btn = ui.icon_button(bar, self.theme_icon(), self.toggle_theme,
                                        lambda: "Light theme" if self.is_dark() else "Dark theme")
        bar.add(self.theme_btn, last=True)

        # ---- input box
        self.entry = ui.textbox(self, height=70)
        self.entry.configure(font=ui.font(self.font_size))
        self.entry.grid(row=2, column=1, sticky="ew", padx=GUTTER, pady=(0, GUTTER))
        self.entry.bind("<Return>", self.on_enter)
        self.entry.bind("<Shift-Return>", lambda _e: None)     # default: newline

        # ---- shortcuts
        self.bind("<Control-n>", lambda _e: self.new_log())
        self.bind("<Control-b>", lambda _e: self.toggle_sidebar())
        self.bind("<Control-f>", lambda _e: self.focus_search())
        self.bind("<Control-comma>", lambda _e: self.open_settings())
        for key, step in (("plus", 1), ("equal", 1), ("KP_Add", 1), ("minus", -1),
                          ("KP_Subtract", -1), ("Key-0", 0)):
            self.bind(f"<Control-{key}>", lambda _e, s=step: self.zoom(s))
        self.protocol("WM_DELETE_WINDOW", self.close)

        self.list.set_items(self.logs)
        if self.logs:
            self.list._open(self.logs[0])
        else:
            self.render()
        self.after(200, self.entry.focus)

    # ------------------------------------------------------------------ data
    def load_logs(self):
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            now = datetime.now().isoformat(timespec="seconds")
            return [{"title": "Welcome", "description": "A sample log. Delete it any time.",
                     "entries": [{"at": now, "text": "Type below and press Enter to add an entry."},
                                 {"at": now, "text": "Right-click a log in the sidebar to rename or export it.\n"
                                                     "Click its trash can twice to delete it."}]}]

    def save_logs(self):
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        DATA_FILE.write_text(json.dumps(self.logs, indent=2), encoding="utf-8")

    # ------------------------------------------------------------- rendering
    def render(self):
        for w in self.content.winfo_children():
            w.destroy()
        self._wrapped = []
        log = self.current
        if log is None:
            ui.label(self.content, "Nothing open. Pick a log on the left or press Ctrl+N.",
                     muted=True).grid(row=0, column=0, sticky="w", padx=14, pady=14)
            return
        ui.label(self.content, log["title"], bold=True, size=self.font_size + 4).grid(
            row=0, column=0, sticky="w", padx=14, pady=(12, 0))
        if log.get("description"):
            d = ui.label(self.content, log["description"], muted=True, size=self.font_size)
            d.grid(row=1, column=0, sticky="w", padx=14)
            self._wrapped.append(d)
        entries = log["entries"] if self.sort.get() == "Oldest first" else list(reversed(log["entries"]))
        if not entries:
            ui.label(self.content, "No entries yet. Type below and press Enter.", muted=True,
                     size=self.font_size).grid(row=2, column=0, sticky="w", padx=14, pady=12)
        for i, e in enumerate(entries):
            box = ctk.CTkFrame(self.content, fg_color="transparent")
            box.grid(row=2 + i, column=0, sticky="ew", padx=14, pady=(12, 0))
            box.grid_columnconfigure(0, weight=1)
            when = datetime.fromisoformat(e["at"]).strftime(self.settings.get("date_format", "%a %b %d, %H:%M"))
            ui.label(box, when, muted=True, size=self.font_size - 2).grid(row=0, column=0, sticky="w")
            body = ctk.CTkLabel(box, text=e["text"], anchor="w", justify="left",
                                text_color=C["text_strong"], font=ui.font(self.font_size))
            body.grid(row=1, column=0, sticky="w")
            self._wrapped.append(body)
            links = ctk.CTkFrame(box, fg_color="transparent")
            links.grid(row=2, column=0, sticky="w")
            ui.link(links, "Copy", lambda e=e: self.copy(e["text"])).pack(side="left", padx=(0, 12))
            ui.link(links, "Delete", lambda e=e: self.delete_entry(e), tone="muted").pack(side="left")
        ctk.CTkFrame(self.content, height=12, fg_color="transparent").grid(row=999, column=0)
        self.after_idle(self.rewrap)

    def rewrap(self):
        width = max(200, self.content.winfo_width() - 60)
        scale = self.content._get_widget_scaling()
        for w in getattr(self, "_wrapped", []):
            try:
                w.configure(wraplength=int(width / scale))
            except Exception:
                pass

    # --------------------------------------------------------------- actions
    def open_log(self, log):
        self.current = log
        self.title(f"{APP_TITLE} - {log['title']}")
        self.render()

    def new_log(self):
        log = {"title": datetime.now().strftime("Log %b %d"), "description": "", "entries": []}
        self.logs.insert(0, log)
        self.save_logs()
        self.list.selected = log
        self.list.refresh()
        self.open_log(log)
        self.entry.focus()
        self.bar.note("New log started")

    def delete_log(self, log):
        self.logs.remove(log)
        self.save_logs()
        if self.current is log:
            self.current = None
            self.title(APP_TITLE)
            self.render()
        self.list.refresh()
        self.bar.note(f"Deleted “{log['title']}”")

    def log_menu(self, log):
        return [("Rename", lambda: self.rename_log(log)), ("Export as text…", lambda: self.export_log(log))]

    def rename_log(self, log):
        def save(values):
            if values["title"]:
                log["title"] = values["title"]
                self.save_logs()
                self.list.refresh()
                if self.current is log:
                    self.open_log(log)
        win = ui.FormWindow(self, "Rename log", save)
        win.section("Rename")
        win.field("Name", win.text("title", log["title"], width=260))
        win.finish()

    def export_log(self, log):
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(parent=self, title="Export log", defaultextension=".txt",
                                            initialfile=f"{log['title']}.txt", filetypes=[("Text", "*.txt")])
        if not path:
            return
        lines = [log["title"], "=" * len(log["title"]), ""]
        for e in log["entries"]:
            lines += [e["at"], e["text"], ""]
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        self.bar.note("Exported")

    def on_enter(self, _e):
        text = self.entry.get("1.0", "end").strip()
        if not text:
            return "break"
        if self.current is None:
            self.new_log()
        self.current["entries"].append({"at": datetime.now().isoformat(timespec="seconds"), "text": text})
        self.save_logs()
        self.entry.delete("1.0", "end")
        self.render()
        if self.sort.get() == "Oldest first":
            self.after(50, lambda: self.content._parent_canvas.yview_moveto(1.0))
        return "break"

    def delete_entry(self, e):
        if not self.settings.get("confirm_delete", True) or ui.ask(
                self, "Delete entry?", "This entry will be removed from the log.", "Delete", danger=True):
            self.current["entries"].remove(e)
            self.save_logs()
            self.render()

    def copy(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        self.bar.note("Copied")

    def edit_description(self):
        if self.current is None:
            self.bar.note("Open a log first", "error")
            return
        ui.toggle_window(self, "description", self.build_description)

    def build_description(self):
        def save(values):
            self.current["description"] = values["description"]
            self.save_logs()
            self.render()
        win = ui.FormWindow(self, "Log description", save)
        win.section("Description")
        win.field("Text", win.text("description", self.current.get("description", ""),
                                   "What this log is for", width=320))
        win.finish()
        return win

    def set_sort(self, value):
        self.settings["sort"] = value
        self.render()

    # -------------------------------------------------------- shell / theme
    def is_dark(self):
        return ctk.get_appearance_mode() == "Dark"

    def theme_icon(self):
        return "sun" if self.is_dark() else "moon"   # shows the theme you'd switch to

    def toggle_theme(self):
        mode = "light" if self.is_dark() else "dark"
        ui.set_mode(mode)
        self.settings["theme"] = mode
        ui.set_icon(self.theme_btn, self.theme_icon())

    def toggle_sidebar(self):
        if self.sidebar.winfo_ismapped():
            self.sidebar.grid_remove()
        else:
            self.sidebar.grid()
        self.settings["sidebar_hidden"] = not self.sidebar.winfo_ismapped()
        self.after_idle(self.rewrap)

    def focus_search(self):
        if not self.sidebar.winfo_ismapped():
            self.toggle_sidebar()
        self.list.search.focus()
        self.list.search.select_range(0, "end")

    def zoom(self, step):
        size = ui.FONT_SIZE if step == 0 else min(ui.FONT_MAX, max(ui.FONT_MIN, self.font_size + step))
        limit = " (largest)" if size == ui.FONT_MAX else " (smallest)" if size == ui.FONT_MIN else ""
        self.bar.note(f"Text size {size}{limit}  ·  Ctrl+0 resets to {ui.FONT_SIZE}")
        if size != self.font_size:
            self.font_size = size
            self.settings["font_size"] = size
            self.entry.configure(font=ui.font(size))
            self.render()

    def open_settings(self):
        """Gear button / Ctrl+,: opens Settings, or closes it if it's already open."""
        ui.toggle_window(self, "settings", self.build_settings)

    def build_settings(self):
        def save(values):
            for k, v in values.items():
                self.settings[k] = v
            if values["font_size"] != self.font_size:
                self.zoom(int(values["font_size"]) - self.font_size)
            self.render()
            self.bar.note("Settings saved")

        win = ui.FormWindow(self, "Settings", save)
        win.section("Display")
        win.field("Text size", win.slider("font_size", ui.FONT_MIN, ui.FONT_MAX, ui.FONT_MAX - ui.FONT_MIN,
                                          self.font_size, lambda v: f"{v:.0f}"),
                  tip="Ctrl + and Ctrl − change it too.")
        win.field("Dates", win.menu("date_format", [("Mon Jan 05, 14:30", "%a %b %d, %H:%M"),
                                                    ("2026-01-05 14:30", "%Y-%m-%d %H:%M"),
                                                    ("01/05/2026 2:30 PM", "%m/%d/%Y %I:%M %p")],
                                    self.settings.get("date_format", "%a %b %d, %H:%M")))
        win.section("Behavior")
        win.field("", win.check("confirm_delete", "Ask before deleting an entry",
                                self.settings.get("confirm_delete", True)))
        win.field("Data", ui.label(win._sec, str(DATA_FILE.parent), muted=True))
        win.finish()
        return win

    def close(self):
        self.settings["geometry"] = self.geometry()
        self.destroy()


if __name__ == "__main__":
    settings = ui.Settings(APP_NAME)
    ui.setup(settings.get("theme", "dark"))
    App().mainloop()
