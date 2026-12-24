"""
CustomTkinter App Template  —  v0.4  (Corporate Dystopia look)
==============================================================
Starting point for desktop tools:

    +------------------------------------------------------------------+
    | Product name            Section  Section  Section  |  (o) (?)    |  <- Header (dark)
    +--------------+---------------------------------------------------+
    | > Page       |                                                   |
    |   Page       |   Page content: headline + white Cards            |
    |   Page       |   on grey canvas                                  |
    | (side nav)   |                                                   |
    +--------------+---------------------------------------------------+
    | * status message                                       clock     |  <- Status bar
    +------------------------------------------------------------------+

Top navigation = SECTIONS.  Side navigation = pages inside the current section.

To start a new app: copy this file, keep corporate_dystopia_theme.py next to it, edit APP / SECTIONS,
replace the sample pages.  Run:  python template_app.py
"""

import datetime as dt
import os
import random

import customtkinter as ctk

import corporate_dystopia_theme as ui
from corporate_dystopia_theme import C, SP, ICON

APP = {
    "name": "Product name",
    "version": "0.3",
    "tagline": "Manager tools for planning, records, and reviews",
    "size": "1280x800",
    "min_size": (1024, 680),
}


# =============================================================================
# PAGE BASE
# =============================================================================
class BasePage(ctk.CTkFrame):
    """One screen. Subclass, set nav_label / nav_icon, build widgets in __init__."""
    nav_label = "Page"
    nav_icon = ICON["document"]

    def __init__(self, master, app: "App"):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.grid_columnconfigure(0, weight=1)

    def on_show(self):
        """Runs each time the page becomes visible: refresh data here."""

    def on_theme_change(self):
        """Runs after light/dark switch: redraw anything drawn manually (canvas charts)."""

    def heading(self, title: str, subtitle: str = "", row: int = 0, action=None):
        """Page headline row on the canvas; optional primary action on the right."""
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=row, column=0, sticky="ew", pady=(0, SP[600]))
        bar.grid_columnconfigure(0, weight=1)
        ui.headline(bar, title, "h1").grid(row=0, column=0, sticky="w")
        if subtitle:
            ui.text(bar, subtitle, weak=True).grid(row=1, column=0, sticky="w")
        if action:
            action(bar).grid(row=0, column=1, rowspan=2, sticky="e")
        return bar


class ScrollPage(BasePage):
    """Page whose content scrolls vertically. Put widgets in self.inner."""

    def __init__(self, master, app):
        super().__init__(master, app)
        self.grid_rowconfigure(0, weight=1)
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                             scrollbar_button_color=C["line"],
                                             scrollbar_button_hover_color=C["line_strong"])
        self.scroll.grid(row=0, column=0, sticky="nsew")
        self.inner = self.scroll
        self.inner.grid_columnconfigure(0, weight=1)


# =============================================================================
# SAMPLE PAGES  — replace with real ones
# =============================================================================
class BarChart(ctk.CTkCanvas):
    """Minimal bar chart drawn with palette series colors. Data: list of (label, value)."""

    def __init__(self, master, data, height=220):
        super().__init__(master, height=height, highlightthickness=0, bd=0)
        self.data = data
        self.bind("<Configure>", lambda _e: self.redraw())

    def _c(self, token):
        return token[1] if ctk.get_appearance_mode() == "Dark" else token[0]

    def redraw(self):
        self.delete("all")
        self.configure(bg=self._c(C["base"]))
        w, h = self.winfo_width(), self.winfo_height()
        if w < 50 or not self.data:
            return
        top, bottom, left = 12, 28, 8
        peak = max(v for _, v in self.data) or 1
        slot = (w - left * 2) / len(self.data)
        bw = min(48, slot * 0.6)
        fam = ui.font("small").cget("family")
        self.create_line(left, h - bottom, w - left, h - bottom, fill=self._c(C["line"]))
        for i, (label, val) in enumerate(self.data):
            x = left + slot * i + (slot - bw) / 2
            y = top + (h - top - bottom) * (1 - val / peak)
            self.create_rectangle(x, y, x + bw, h - bottom, width=0,
                                  fill=ui.CHART_SERIES[i % len(ui.CHART_SERIES)])
            self.create_text(x + bw / 2, y - 8, text=str(val), font=(fam, 9),
                             fill=self._c(C["text_weak"]))
            self.create_text(x + bw / 2, h - bottom + 14, text=label, font=(fam, 9),
                             fill=self._c(C["text_weaker"]))


class DashboardPage(ScrollPage):
    nav_label = "Dashboard"
    nav_icon = ICON["home"]

    def __init__(self, master, app):
        super().__init__(master, app)
        p = self.inner
        for c in range(3):
            p.grid_columnconfigure(c, weight=1, uniform="tiles")
        bar = ctk.CTkFrame(p, fg_color="transparent")
        bar.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, SP[600]))
        bar.grid_columnconfigure(0, weight=1)
        ui.headline(bar, "Dashboard").grid(row=0, column=0, sticky="w")
        ui.text(bar, "Key numbers for your area at a glance.", weak=True).grid(row=1, column=0, sticky="w")
        ui.primary_button(bar, "New record", lambda: app.go("records", "form"), width=140,
                          ).grid(row=0, column=1, rowspan=2, sticky="e")

        ui.Notification(p, "Data refreshed from the plant system at 06:00. Next sync tonight.",
                        "info").grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, SP[400]))

        tiles = [("Open requests", "128", "+12 this week", "primary"),
                 ("On time", "86 %", "+3.1 % vs last month", "success"),
                 ("Overdue", "7", "+2 since yesterday", "danger")]
        for i, (lbl, val, note, var) in enumerate(tiles):
            ui.StatTile(p, lbl, val, note, var).grid(
                row=2, column=i, sticky="nsew", padx=(0 if i == 0 else SP[400], 0))

        chart_card = ui.Card(p)
        chart_card.grid(row=3, column=0, columnspan=2, sticky="nsew", pady=SP[400], padx=(0, SP[400]))
        ui.headline(chart_card.body, "Requests by plant", "h3").grid(row=0, column=0, sticky="w")
        self.chart = BarChart(chart_card.body, [("PLT-A", 42), ("PLT-B", 31), ("PLT-C", 27),
                                                ("PLT-D", 18), ("PLT-E", 10)])
        self.chart.grid(row=1, column=0, sticky="ew", pady=(SP[400], 0))

        job = ui.Card(p)
        job.grid(row=3, column=2, sticky="nsew", pady=SP[400])
        ui.headline(job.body, "Export job", "h3").grid(row=0, column=0, sticky="w")
        ui.text(job.body, "Build the weekly report file.", weak=True).grid(row=1, column=0, sticky="w")
        self.bar = ui.progress(job.body)
        self.bar.grid(row=2, column=0, sticky="ew", pady=(SP[600], SP[200]))
        self.bar_lbl = ctk.CTkLabel(job.body, text="Idle", font=ui.font("small"),
                                    text_color=C["text_weaker"], anchor="w")
        self.bar_lbl.grid(row=3, column=0, sticky="ew")
        btns = ctk.CTkFrame(job.body, fg_color="transparent")
        btns.grid(row=4, column=0, sticky="e", pady=(SP[600], 0))
        ui.secondary_button(btns, "Reset", self.reset, width=90).pack(side="left", padx=(0, SP[300]))
        ui.primary_button(btns, "Run", self.run, width=90).pack(side="left")

        tabs_card = ui.Card(p, padding=SP[600])
        tabs_card.grid(row=4, column=0, columnspan=3, sticky="ew")
        tabs = ui.UnderlineTabs(tabs_card.body, ["Activity", "Notes", "Help"])
        tabs.grid(row=0, column=0, sticky="ew")
        for i in range(5):
            ctk.CTkLabel(tabs.tab("Activity"), text="", image=ui.icon(ICON["check"], C["success"], 14)
                         ).grid(row=i, column=0, sticky="w")
            ui.text(tabs.tab("Activity"), f"Request #{1040 + i} approved by line manager",
                    ).grid(row=i, column=1, sticky="w", padx=SP[200], pady=SP[50])
        notes = ui.textarea(tabs.tab("Notes"), height=120)
        notes.pack(fill="x")
        notes.insert("1.0", "Free-form notes. Saved with the record.")
        ui.text(tabs.tab("Help"), "Questions? Contact the tool owner. Press Ctrl+Q to quit.",
                weak=True).pack(anchor="w")
        tabs.tab("Activity").grid_columnconfigure(1, weight=1)

        self._v = 0.0

    def on_theme_change(self):
        self.chart.redraw()

    def run(self):
        self._v = 0.0
        self.app.status("Export running…", "info")
        self._tick()

    def _tick(self):
        self._v = min(1.0, self._v + random.uniform(0.03, 0.09))
        self.bar.set(self._v)
        self.bar_lbl.configure(text=f"{self._v:.0%} complete")
        if self._v < 1:
            self.after(80, self._tick)
        else:
            self.app.status("Export finished", "success")

    def reset(self):
        self._v = 0
        self.bar.set(0)
        self.bar_lbl.configure(text="Idle")
        self.app.status("Ready")


class FormPage(ScrollPage):
    """Form card: selects, date, inputs, checkboxes, note."""
    nav_label = "New record"
    nav_icon = ICON["edit"]

    def __init__(self, master, app):
        super().__init__(master, app)
        card = ui.Card(self.inner, padding=SP[1000])
        card.grid(row=0, column=0, sticky="ew")
        b = card.body
        b.grid_columnconfigure((0, 1, 2), weight=1, uniform="f")
        gap = SP[400]

        ui.headline(b, "New record").grid(row=0, column=0, columnspan=3, sticky="w")
        ui.text(b, "Fill in the details below. Fields marked * are required.", weak=True
                ).grid(row=1, column=0, columnspan=3, sticky="w", pady=(SP[200], 0))

        def section(row, title):
            ui.headline(b, title, "h2").grid(row=row, column=0, columnspan=3, sticky="w",
                                             pady=(SP[1000], SP[400]))

        def field(row, col, label, widget, span=1, required=False):
            px = (0 if col == 0 else gap // 2, 0 if col + span >= 3 else gap // 2)
            ui.field_label(b, label, required).grid(row=row, column=col, columnspan=span,
                                                     sticky="w", padx=px)
            widget.grid(row=row + 1, column=col, columnspan=span, sticky="ew", padx=px,
                        pady=(SP[100], SP[400]))
            return widget

        section(2, "Details")
        self.plant = field(3, 0, "Plant", ui.select(b, ["PLT-A", "PLT-B", "PLT-C", "PLT-D"]))
        self.category = field(3, 1, "Category", ui.select(b, ["General", "Hardware", "Software", "Other"]))
        self.due = field(3, 2, "Due date (MM/DD/YYYY)", ui.entry(b, "MM/DD/YYYY"), required=True)

        section(5, "Contact")
        self.name = field(6, 0, "Name", ui.entry(b, "Jane Doe"), span=2, required=True)
        self.email = field(6, 2, "Email", ui.entry(b, "jane.doe@example.com"))

        section(8, "Options")
        opts = ctk.CTkFrame(b, fg_color="transparent")
        opts.grid(row=9, column=0, columnspan=3, sticky="ew")
        opts.grid_columnconfigure((0, 1), weight=1, uniform="o")
        self.checks = [ui.checkbox(opts, t, checked=i < 2) for i, t in
                       enumerate(["Notify requester", "Add to weekly report", "Needs approval",
                                  "Confidential"])]
        for i, cb in enumerate(self.checks):
            cb.grid(row=i // 2, column=i % 2, sticky="w", pady=SP[200])

        prio = ctk.CTkFrame(b, fg_color="transparent")
        prio.grid(row=10, column=0, columnspan=3, sticky="ew", pady=(SP[400], 0))
        ui.field_label(prio, "Priority").pack(side="left", padx=(0, SP[600]))
        self.priority = ctk.StringVar(value="Medium")
        for v in ("Low", "Medium", "High"):
            ui.radio(prio, v, v, self.priority).pack(side="left", padx=(0, SP[600]))
        self.active = ui.toggle(prio, "Active", on=True)
        self.active.pack(side="right")

        self.qty_lbl = ui.field_label(b, "Quantity: 5")
        self.qty_lbl.grid(row=11, column=0, columnspan=3, sticky="w", pady=(SP[600], SP[200]))
        self.qty = ui.slider(b, 0, 20, 20, lambda v: self.qty_lbl.configure(text=f"Quantity: {int(v)}"))
        self.qty.set(5)
        self.qty.grid(row=12, column=0, columnspan=3, sticky="ew")

        section(13, "Additional note")
        self.note = ui.textarea(b, height=100)
        self.note.grid(row=14, column=0, columnspan=3, sticky="ew")

        self.error = ctk.CTkLabel(b, text="", font=ui.font("small"), text_color=C["danger"], anchor="w")
        self.error.grid(row=15, column=0, columnspan=3, sticky="w", pady=(SP[300], 0))
        btns = ctk.CTkFrame(b, fg_color="transparent")
        btns.grid(row=16, column=0, columnspan=3, sticky="e", pady=(SP[600], 0))
        ui.secondary_button(btns, "Cancel", self.clear).pack(side="left", padx=(0, SP[400]))
        ui.primary_button(btns, "Save", self.save).pack(side="left")

    def save(self):
        errors = []
        ui.mark_invalid(self.name, not self.name.get().strip())
        if not self.name.get().strip():
            errors.append("Name is required.")
        try:
            due = dt.datetime.strptime(self.due.get().strip(), "%m/%d/%Y").date()
            ui.mark_invalid(self.due, False)
        except ValueError:
            due = None
            ui.mark_invalid(self.due, True)
            errors.append("Due date must be MM/DD/YYYY.")
        if errors:
            self.error.configure(text="  ".join(errors))
            self.app.status("Please fix the highlighted fields", "danger")
            return
        rec = {"id": f"R-{random.randint(2000, 9999)}", "name": self.name.get().strip(),
               "plant": self.plant.get(), "status": "Open", "qty": int(self.qty.get()),
               "due": due.strftime("%m/%d/%Y")}
        self.app.pages["table"].rows.insert(0, rec)
        self.app.status(f"Saved {rec['id']} for {rec['name']}", "success")
        self.clear()

    def clear(self):
        for e in (self.name, self.email, self.due):
            e.delete(0, "end")
            ui.mark_invalid(e, False)
        self.note.delete("1.0", "end")
        self.qty.set(5)
        self.qty_lbl.configure(text="Quantity: 5")
        self.priority.set("Medium")
        self.error.configure(text="")
        self.focus()  # drop focus so placeholders reappear


class TablePage(BasePage):
    """Filterable table like the web AG Grid example, with status tags and row actions."""
    nav_label = "All records"
    nav_icon = ICON["table"]

    COLUMNS = (("ID", 1), ("Name", 3), ("Plant", 1), ("Status", 1), ("Qty", 1), ("Due", 1), ("", 1))
    STATUS_TAG = {"Open": "info", "In progress": "warning", "Done": "success", "Blocked": "danger"}

    def __init__(self, master, app):
        super().__init__(master, app)
        self.grid_rowconfigure(2, weight=1)
        names = ["Alex Kim", "Sam Lee", "Jordan Diaz", "Taylor Brooks", "Chris Novak", "Pat Rivera"]
        self.rows = [{"id": f"R-{1000 + i}", "name": random.choice(names),
                      "plant": random.choice(["PLT-A", "PLT-B", "PLT-C", "PLT-D"]),
                      "status": random.choice(list(self.STATUS_TAG)), "qty": random.randint(1, 40),
                      "due": (dt.date.today() + dt.timedelta(days=random.randint(-5, 30))).strftime("%m/%d/%Y")}
                     for i in range(40)]

        self.heading("All records", "Search, filter, and manage records.")

        tools = ctk.CTkFrame(self, fg_color="transparent")
        tools.grid(row=1, column=0, sticky="ew", pady=(0, SP[400]))
        self.search = ui.entry(tools, f"Search name or ID", width=280)
        self.search.pack(side="left")
        self.search.bind("<KeyRelease>", lambda _e: self.refresh())
        self.status_filter = ui.select(tools, ["All statuses", *self.STATUS_TAG], width=180,
                                       command=lambda _v: self.refresh())
        self.status_filter.pack(side="left", padx=SP[300])
        self.count = ctk.CTkLabel(tools, text="", font=ui.font("small"), text_color=C["text_weaker"])
        self.count.pack(side="right")

        card = ui.Card(self, padding=0)
        card.grid(row=2, column=0, sticky="nsew")
        card.body.grid_rowconfigure(2, weight=1)
        head = ctk.CTkFrame(card.body, fg_color="transparent", height=44)
        head.grid(row=0, column=0, sticky="ew", padx=(SP[400], SP[400] + 16))
        self._cols(head)
        for c, (n, _w) in enumerate(self.COLUMNS):
            ctk.CTkLabel(head, text=n, font=ui.font("label"), text_color=C["text"], anchor="w"
                         ).grid(row=0, column=c, sticky="ew", padx=SP[200], pady=SP[300])
        ui.divider(card.body).grid(row=1, column=0, sticky="ew")
        self.list = ctk.CTkScrollableFrame(card.body, fg_color="transparent",
                                           scrollbar_button_color=C["line"],
                                           scrollbar_button_hover_color=C["line_strong"])
        self.list.grid(row=2, column=0, sticky="nsew", padx=(SP[400] - 6, SP[100]), pady=SP[100])
        self.list.grid_columnconfigure(0, weight=1)

    def _cols(self, frame):
        for c, (_n, w) in enumerate(self.COLUMNS):
            frame.grid_columnconfigure(c, weight=w, uniform="col")

    def on_show(self):
        self.refresh()

    def refresh(self):
        for w in self.list.winfo_children():
            w.destroy()
        q = self.search.get().lower()
        f = self.status_filter.get()
        shown = [r for r in self.rows if (q in r["name"].lower() or q in r["id"].lower())
                 and (f == "All statuses" or r["status"] == f)]
        for i, r in enumerate(shown):
            row = ctk.CTkFrame(self.list, corner_radius=0, height=40,
                               fg_color=C["stripe"] if i % 2 else "transparent")
            row.grid(row=i, column=0, sticky="ew")
            self._cols(row)
            for c, key in enumerate(("id", "name", "plant")):
                ui.text(row, r[key]).grid(row=0, column=c, sticky="ew", padx=SP[200], pady=SP[200])
            ui.tag(row, r["status"], self.STATUS_TAG[r["status"]]).grid(row=0, column=3, sticky="w", padx=SP[200])
            ui.text(row, str(r["qty"])).grid(row=0, column=4, sticky="ew", padx=SP[200])
            ui.text(row, r["due"]).grid(row=0, column=5, sticky="ew", padx=SP[200])
            ui.tertiary_button(row, "Delete", lambda rec=r: self.delete(rec), width=70, height=28,
                               text_color=C["danger"], hover_color=C["danger_weak"]
                               ).grid(row=0, column=6, sticky="e", padx=SP[100])
        self.count.configure(text=f"{len(shown)} of {len(self.rows)} records")

    def delete(self, rec):
        if ui.ConfirmDialog(self.app, "Delete record?",
                            f"{rec['id']} ({rec['name']}) will be removed. This cannot be undone.",
                            confirm_text="Delete", danger=True).result:
            self.rows.remove(rec)
            self.refresh()
            self.app.status(f"Deleted {rec['id']}", "warning")


class DirectoryPage(BasePage):
    """Master / detail: searchable list on the left, edit form card on the right.
    Ported from the WPF EmployeesWindow layout."""
    nav_label = "Directory"
    nav_icon = ICON["people"]

    FIELDS = (("number", "Employee number", True), ("first", "First name", True),
              ("last", "Last name", True), ("position", "Position", False),
              ("department", "Department", False), ("email", "Email", False))

    def __init__(self, master, app):
        super().__init__(master, app)
        self.grid_columnconfigure(0, weight=0, minsize=300)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        first = ["Alex", "Sam", "Jordan", "Taylor", "Chris", "Pat", "Morgan", "Casey", "Riley", "Drew"]
        last = ["Kim", "Lee", "Diaz", "Brooks", "Novak", "Rivera", "Patel", "Schmidt", "Okafor", "Lund"]
        self.people = [{"number": f"{40100 + i}", "first": f, "last": l, "position": "Specialist",
                        "department": random.choice(["Assembly", "Logistics", "Quality", "IT"]),
                        "email": f"{f.lower()}.{l.lower()}@example.com", "archived": i % 7 == 6}
                       for i, (f, l) in enumerate(zip(first, last))]
        self.selected: dict | None = None

        # ---- left: master list
        left = ctk.CTkFrame(self, fg_color="transparent", width=300)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, SP[600]))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(3, weight=1)
        ui.primary_button(left, "Add person", self.new).grid(row=0, column=0, sticky="ew")
        self.search = ui.entry(left, "Search")
        self.search.grid(row=1, column=0, sticky="ew", pady=(SP[400], SP[200]))
        self.search.bind("<KeyRelease>", lambda _e: self.refresh())
        self.show_archived = ui.checkbox(left, "Show archived", command=self.refresh)
        self.show_archived.grid(row=2, column=0, sticky="w", pady=(0, SP[300]))
        box = ui.Card(left, padding=SP[100])
        box.grid(row=3, column=0, sticky="nsew")
        box.body.grid_rowconfigure(0, weight=1)
        self.list = ctk.CTkScrollableFrame(box.body, fg_color="transparent",
                                           scrollbar_button_color=C["line"],
                                           scrollbar_button_hover_color=C["line_strong"])
        self.list.grid(row=0, column=0, sticky="nsew")
        self.list.grid_columnconfigure(0, weight=1)

        # ---- right: detail card
        card = ui.Card(self)
        card.grid(row=0, column=1, sticky="nsew")
        b = card.body
        b.grid_columnconfigure((0, 1), weight=1, uniform="d")
        self.detail_title = ui.headline(b, "Person information", "h2")
        self.detail_title.grid(row=0, column=0, columnspan=2, sticky="w")
        hint = ctk.CTkFrame(b, fg_color="transparent")
        hint.grid(row=1, column=0, columnspan=2, sticky="w", pady=(SP[100], SP[600]))
        ctk.CTkLabel(hint, text="*", font=ui.font("small"), text_color=C["danger"]).pack(side="left")
        ctk.CTkLabel(hint, text=" Required fields", font=ui.font("small"),
                     text_color=C["text_weaker"]).pack(side="left")
        self.inputs: dict[str, ctk.CTkEntry] = {}
        for i, (key, label, req) in enumerate(self.FIELDS):
            r, c = 2 + (i // 2) * 2, i % 2
            px = (0, SP[200]) if c == 0 else (SP[200], 0)
            ui.field_label(b, label, req).grid(row=r, column=c, sticky="w", padx=px)
            e = ui.entry(b)
            e.grid(row=r + 1, column=c, sticky="ew", padx=px, pady=(SP[100], SP[400]))
            self.inputs[key] = e
        btns = ctk.CTkFrame(b, fg_color="transparent")
        btns.grid(row=20, column=0, columnspan=2, sticky="ew", pady=(SP[600], 0))
        self.delete_btn = ui.tertiary_button(btns, "Delete", self.delete, text_color=C["danger"],
                                             hover_color=C["danger_weak"])
        self.delete_btn.pack(side="left")
        self.save_btn = ui.primary_button(btns, "Add", self.save)
        self.save_btn.pack(side="right")
        self.archive_btn = ui.secondary_button(btns, "Archive", self.archive)
        self.archive_btn.pack(side="right", padx=(0, SP[400]))
        self.new()

    def on_show(self):
        self.refresh()

    def refresh(self):
        for w in self.list.winfo_children():
            w.destroy()
        q = self.search.get().lower()
        for p in self.people:
            if p["archived"] and not self.show_archived.get():
                continue
            name = f"{p['last']}, {p['first']}"
            if q and q not in name.lower() and q not in p["number"]:
                continue
            on = p is self.selected
            row = ctk.CTkButton(self.list, text=f"{name}" + ("   (archived)" if p["archived"] else ""),
                                anchor="w", height=34, corner_radius=ui.RADIUS_S, font=ui.font("body"),
                                fg_color=C["primary_subtle"] if on else "transparent",
                                hover_color=C["quiet_hover"],
                                text_color=C["primary"] if on else (C["text_weaker"] if p["archived"] else C["text"]),
                                command=lambda rec=p: self.select(rec))
            row.grid(sticky="ew", pady=1)

    def select(self, rec):
        self.selected = rec
        for key, e in self.inputs.items():
            e.delete(0, "end")
            e.insert(0, rec[key])
            ui.mark_invalid(e, False)
        self.detail_title.configure(text=f"{rec['first']} {rec['last']}")
        self.save_btn.configure(text="Update")
        self.archive_btn.configure(state="normal", text="Restore" if rec["archived"] else "Archive")
        self.delete_btn.configure(state="normal")
        self.refresh()

    def new(self):
        self.selected = None
        for e in self.inputs.values():
            e.delete(0, "end")
            ui.mark_invalid(e, False)
        self.detail_title.configure(text="New person")
        self.save_btn.configure(text="Add")
        self.archive_btn.configure(state="disabled", text="Archive")
        self.delete_btn.configure(state="disabled")
        self.refresh()

    def save(self):
        vals = {k: e.get().strip() for k, e in self.inputs.items()}
        missing = [k for k, _l, req in self.FIELDS if req and not vals[k]]
        for k, e in self.inputs.items():
            ui.mark_invalid(e, k in missing)
        if missing:
            self.app.status("Fill in the required fields", "danger")
            return
        if self.selected is None:
            self.selected = {**vals, "archived": False}
            self.people.append(self.selected)
            self.app.status(f"Added {vals['first']} {vals['last']}", "success")
        else:
            self.selected.update(vals)
            self.app.status(f"Updated {vals['first']} {vals['last']}", "success")
        self.select(self.selected)

    def archive(self):
        if self.selected:
            self.selected["archived"] = not self.selected["archived"]
            self.app.status(("Archived " if self.selected["archived"] else "Restored ") + self.selected["first"], "warning")
            self.select(self.selected)

    def delete(self):
        p = self.selected
        if p and ui.ConfirmDialog(self.app, "Delete person?",
                                  f"{p['first']} {p['last']} will be permanently removed.",
                                  confirm_text="Delete", danger=True).result:
            self.people.remove(p)
            self.app.status(f"Deleted {p['first']} {p['last']}", "warning")
            self.new()


class SettingsPage(ScrollPage):
    nav_label = "Appearance"
    nav_icon = ICON["settings"]

    def __init__(self, master, app):
        super().__init__(master, app)
        card = ui.Card(self.inner)
        card.grid(row=0, column=0, sticky="ew")
        b = card.body
        b.grid_columnconfigure(1, weight=1)
        ui.headline(b, "Appearance", "h2").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, SP[600]))

        ui.field_label(b, "Theme").grid(row=1, column=0, sticky="w", pady=SP[300])
        self.theme = ui.select(b, ["Light", "Dark", "System"], command=lambda v: app.set_theme(v))
        self.theme.set(ctk.get_appearance_mode())
        self.theme.grid(row=1, column=1, sticky="w", padx=SP[600])

        ui.field_label(b, "Interface scale").grid(row=2, column=0, sticky="w", pady=SP[300])
        scale = ui.select(b, ["90%", "100%", "110%", "125%"],
                          command=lambda v: ctk.set_widget_scaling(int(v[:-1]) / 100))
        scale.set("100%")
        scale.grid(row=2, column=1, sticky="w", padx=SP[600])

        swatch = ui.Card(self.inner)
        swatch.grid(row=1, column=0, sticky="ew", pady=SP[400])
        ui.headline(swatch.body, "Palette", "h2").grid(row=0, column=0, sticky="w", pady=(0, SP[400]))
        grid = ctk.CTkFrame(swatch.body, fg_color="transparent")
        grid.grid(row=1, column=0, sticky="w")
        for i, hexv in enumerate(ui.PALETTE.values()):
            cell = ctk.CTkFrame(grid, fg_color="transparent")
            cell.grid(row=i // 6, column=i % 6, padx=(0, SP[400]), pady=(0, SP[400]), sticky="w")
            ctk.CTkFrame(cell, width=110, height=40, corner_radius=ui.RADIUS_S, fg_color=hexv,
                         border_width=1, border_color=C["line"]).pack(anchor="w")
            ctk.CTkLabel(cell, text=hexv, font=ui.font("small"), justify="left",
                         text_color=C["text_weaker"], anchor="w").pack(anchor="w")

    def on_show(self):
        self.theme.set(ctk.get_appearance_mode())


# =============================================================================
# NAVIGATION MAP  — sections (top nav) -> pages (side nav)
# =============================================================================
SECTIONS = {
    # key:       (label,      [(page_key, PageClass), ...])
    "overview": ("Overview", [("dashboard", DashboardPage)]),
    "records":  ("Records",  [("form", FormPage), ("table", TablePage)]),
    "people":   ("People",   [("directory", DirectoryPage)]),
    "settings": ("Settings", [("appearance", SettingsPage)]),
}

# Launcher (home screen) tiles: (title, description, accent, section_key).
# Set LAUNCHER = None to open straight into the first section.
LAUNCHER = [
    ("Dashboard", "Key numbers and recent activity", ui.PALETTE["cornflower"], "overview"),
    ("Records", "Create, search, and manage records", ui.PALETTE["terracotta"], "records"),
    ("People", "Directory of direct reports", ui.PALETTE["yellow_orange"], "people"),
    ("Settings", "Appearance and preferences", ui.PALETTE["viola"], "settings"),
]
HERO_IMAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "hero.png")


# =============================================================================
# APP SHELL
# =============================================================================
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP['name']}  ·  v{APP['version']}")
        self.geometry(APP["size"])
        self.minsize(*APP["min_size"])
        self.configure(fg_color=C["canvas"])
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # header
        self.header = ui.Header(self, APP["name"])
        self.header.grid(row=0, column=0, columnspan=2, sticky="ew")
        for key, (label, _pages) in SECTIONS.items():
            self.header.add_nav(key, label, lambda k=key: self.go(k))
        if LAUNCHER:
            self.header.add_action(ICON["home"], self.home)
        self.header.add_action(ICON["bell"], lambda: self.status("No new notifications", "info"))
        self.header.add_action(ICON["theme"], self.toggle_theme)
        self.header.add_action(ICON["help"], lambda: self.status("Help: contact the tool owner", "info"))

        # side nav + content
        self.side = ui.SideNavigation(self)
        self.side.grid(row=1, column=0, sticky="nsw")
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=1, column=1, sticky="nsew", padx=SP[800], pady=(SP[800], SP[400]))
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        # status bar
        sb = ctk.CTkFrame(self, height=28, corner_radius=0, fg_color=C["base"])
        sb.grid(row=2, column=0, columnspan=2, sticky="ew")
        ui.divider(sb).place(relx=0, rely=0, relwidth=1)
        self._dot = ctk.CTkLabel(sb, text="●", font=ui.font("small"), text_color=C["success"])
        self._dot.pack(side="left", padx=(SP[400], SP[200]))
        self._msg = ctk.CTkLabel(sb, text="Ready", font=ui.font("small"), text_color=C["text_weaker"])
        self._msg.pack(side="left")
        self._clock = ctk.CTkLabel(sb, text="", font=ui.font("small"), text_color=C["text_weaker"])
        self._clock.pack(side="right", padx=SP[400])
        self._tick_clock()

        # pages
        self.pages: dict[str, BasePage] = {}
        for _label, pages in SECTIONS.values():
            for key, cls in pages:
                page = cls(self.content, self)
                page.grid(row=0, column=0, sticky="nsew")
                self.pages[key] = page
        self.section = ""
        self.launcher = None
        if LAUNCHER:
            self.launcher = ui.Launcher(
                self, APP["name"], APP.get("tagline", ""),
                [(t, d, a, lambda k=key: self.go(k)) for t, d, a, key in LAUNCHER],
                image_path=HERO_IMAGE if os.path.exists(HERO_IMAGE) else None,
                on_exit=self.destroy)
            self.home()
        else:
            self.go(next(iter(SECTIONS)))

        self.bind("<Control-q>", lambda _e: self.destroy())

    # --- navigation ------------------------------------------------------------
    def home(self):
        """Show the full-window launcher over everything."""
        self.launcher.place(x=0, y=0, relwidth=1, relheight=1)
        self.launcher.lift()

    def go(self, section: str, page: str | None = None):
        if self.launcher:
            self.launcher.place_forget()
        if section != self.section:
            self.section = section
            self.header.set_active(section)
            self.side.clear()
            for key, cls in SECTIONS[section][1]:
                self.side.add_item(key, cls.nav_label, cls.nav_icon, lambda k=key: self.show(k))
        self.show(page or SECTIONS[section][1][0][0])

    def show(self, key: str):
        page = self.pages[key]
        page.tkraise()
        page.on_show()
        self.side.set_active(key)

    # --- feedback / theme --------------------------------------------------------
    def status(self, message: str, level: str = "success"):
        """level: success | info | warning | danger"""
        self._msg.configure(text=message)
        self._dot.configure(text_color=C.get(level, C["success"]))

    def set_theme(self, mode: str):
        ctk.set_appearance_mode(mode.lower())
        self.after(50, lambda: [p.on_theme_change() for p in self.pages.values()])

    def toggle_theme(self):
        self.set_theme("light" if ctk.get_appearance_mode() == "Dark" else "dark")

    def _tick_clock(self):
        self._clock.configure(text=dt.datetime.now().strftime("%a %m/%d/%Y  %I:%M %p"))
        self.after(15_000, self._tick_clock)


if __name__ == "__main__":
    ui.setup("light")
    App().mainloop()
