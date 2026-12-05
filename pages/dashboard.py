#!/usr/bin/env python3
"""
Dashboard Page
Central hub with real-time stats, low stock alerts, recent activity, and quick actions
"""
import customtkinter as ctk
from datetime import datetime, timedelta
from modules.ui_components import StandardLabel, StandardButton
from modules.db_manager import db_manager


class DashboardPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None

        # Color scheme
        self.colors = {
            'primary': '#2563eb',
            'primary_light': '#3b82f6',
            'success': '#16a34a',
            'success_bg': '#dcfce7',
            'danger': '#dc2626',
            'danger_bg': '#fee2e2',
            'warning': '#f59e0b',
            'warning_bg': '#fef3c7',
            'info': '#0891b2',
            'info_bg': '#cffafe',
            'purple': '#7c3aed',
            'purple_bg': '#ede9fe',
            'text_primary': '#1e293b',
            'text_secondary': '#64748b',
            'border': '#e2e8f0',
            'card_bg': ('gray90', 'gray17'),
        }

        # Stat label references
        self.stat_labels = {}
        # Dynamic widget containers for refresh
        self.low_stock_container = None
        self.recent_checkin_container = None
        self.recent_issue_container = None
        self.top_chemicals_container = None

        self.create_widgets()
        self.load_dashboard_data()

    def create_widgets(self):
        """Create dashboard with real data panels"""
        self.frame = ctk.CTkFrame(self.parent)
        self.frame.pack(fill="both", expand=True)

        # Main scrollable container
        self.main_scroll = ctk.CTkScrollableFrame(self.frame, fg_color="transparent")
        self.main_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        self.main_scroll.grid_columnconfigure(0, weight=1)

        # ━━━ Header ━━━
        self._create_header(self.main_scroll)

        # ━━━ Stats Cards Row ━━━
        self._create_stats_row(self.main_scroll)

        # ━━━ Quick Actions Row ━━━
        self._create_quick_actions(self.main_scroll)

        # ━━━ Two-column panels ━━━
        panels_frame = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        panels_frame.pack(fill="x", padx=5, pady=(5, 10))
        panels_frame.grid_columnconfigure(0, weight=1)
        panels_frame.grid_columnconfigure(1, weight=1)

        # Left: Low Stock Alerts
        self._create_low_stock_panel(panels_frame, row=0, col=0)

        # Right: Top Chemicals by Stock
        self._create_top_chemicals_panel(panels_frame, row=0, col=1)

        # ━━━ Another two-column row ━━━
        activity_frame = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        activity_frame.pack(fill="x", padx=5, pady=(0, 10))
        activity_frame.grid_columnconfigure(0, weight=1)
        activity_frame.grid_columnconfigure(1, weight=1)

        # Left: Recent Check-Ins
        self._create_recent_checkins_panel(activity_frame, row=0, col=0)

        # Right: Recent Issues
        self._create_recent_issues_panel(activity_frame, row=0, col=1)

    # ─────────────────────────────────────────────
    # HEADER
    # ─────────────────────────────────────────────
    def _create_header(self, parent):
        header = ctk.CTkFrame(parent, corner_radius=14,
                              border_width=2, border_color=self.colors['primary'])
        header.pack(fill="x", padx=5, pady=(5, 12))

        inner = ctk.CTkFrame(header, fg_color="transparent")
        inner.pack(fill="x", padx=25, pady=18)

        title = ctk.CTkLabel(inner, text="📊 Chemical Inventory Dashboard",
                             font=("Segoe UI", 24, "bold"), anchor="w")
        title.pack(side="left")

        current_date = datetime.now().strftime("%A, %B %d, %Y")
        date_lbl = ctk.CTkLabel(inner, text=f"📅 {current_date}",
                                font=("Segoe UI", 14),
                                text_color=self.colors['text_secondary'], anchor="e")
        date_lbl.pack(side="right")

    # ─────────────────────────────────────────────
    # STAT CARDS
    # ─────────────────────────────────────────────
    def _create_stats_row(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=5, pady=(0, 8))
        for i in range(6):
            row.grid_columnconfigure(i, weight=1, uniform="stat")

        cards = [
            ("total_chemicals",  "🧪", "Total Chemicals", "0", self.colors['primary'], "#dbeafe"),
            ("low_stock",        "⚠️", "Low Stock",       "0", self.colors['danger'],  self.colors['danger_bg']),
            ("out_of_stock",     "🚫", "Out of Stock",    "0", "#b91c1c",              "#fecaca"),
            ("today_checkins",   "📥", "Today Check-In",  "0", self.colors['success'], self.colors['success_bg']),
            ("today_issues",     "📤", "Today Issued",    "0", self.colors['warning'], self.colors['warning_bg']),
            ("total_suppliers",  "🏭", "Suppliers",       "0", self.colors['purple'],  self.colors['purple_bg']),
        ]

        for idx, (key, icon, title, val, accent, bg) in enumerate(cards):
            card = ctk.CTkFrame(row, corner_radius=12, border_width=2,
                                border_color=accent, fg_color=bg)
            card.grid(row=0, column=idx, padx=5, pady=5, sticky="nsew")
            card.grid_propagate(False)
            card.configure(height=105)

            icon_lbl = ctk.CTkLabel(card, text=icon, font=("Segoe UI", 22))
            icon_lbl.pack(pady=(12, 0))

            val_lbl = ctk.CTkLabel(card, text=val, font=("Segoe UI", 22, "bold"),
                                   text_color=accent)
            val_lbl.pack(pady=(2, 0))

            title_lbl = ctk.CTkLabel(card, text=title, font=("Segoe UI", 11),
                                     text_color=self.colors['text_secondary'])
            title_lbl.pack(pady=(0, 8))

            self.stat_labels[key] = val_lbl

    # ─────────────────────────────────────────────
    # QUICK ACTIONS
    # ─────────────────────────────────────────────
    def _create_quick_actions(self, parent):
        frame = ctk.CTkFrame(parent, corner_radius=12, border_width=1,
                             border_color=self.colors['border'])
        frame.pack(fill="x", padx=5, pady=(0, 8))

        title = ctk.CTkLabel(frame, text="⚡ Quick Actions",
                             font=("Segoe UI", 14, "bold"), anchor="w")
        title.pack(padx=15, pady=(10, 5), anchor="w")

        btn_row = ctk.CTkFrame(frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=15, pady=(0, 12))

        actions = [
            ("📥 New Check-In",     self.colors['success'],  lambda: self.app.show_page("checkin")),
            ("📤 New Issue",         self.colors['warning'],  lambda: self.app.show_page("add_issue")),
            ("📦 Current Inventory", self.colors['primary'],  lambda: self.app.show_page("current_inventory")),
            ("📅 Date Wise Report",  self.colors['purple'],   lambda: self.app.show_page("date_wise_report")),
            ("📈 Reports",           self.colors['info'],     lambda: self.app.show_page("reports")),
        ]

        for text, color, cmd in actions:
            btn = ctk.CTkButton(btn_row, text=text, command=cmd,
                                width=160, height=36, corner_radius=8,
                                font=("Segoe UI", 12, "bold"),
                                fg_color=color, hover_color=color)
            btn.pack(side="left", padx=4)

    # ─────────────────────────────────────────────
    # LOW STOCK ALERTS
    # ─────────────────────────────────────────────
    def _create_low_stock_panel(self, parent, row, col):
        panel = ctk.CTkFrame(parent, corner_radius=12, border_width=1,
                             border_color=self.colors['danger'])
        panel.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")

        title = ctk.CTkLabel(panel, text="🚨 Low Stock Alerts",
                             font=("Segoe UI", 14, "bold"), anchor="w",
                             text_color=self.colors['danger'])
        title.pack(padx=15, pady=(12, 5), anchor="w")

        self.low_stock_container = ctk.CTkFrame(panel, fg_color="transparent")
        self.low_stock_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # ─────────────────────────────────────────────
    # TOP CHEMICALS BY STOCK
    # ─────────────────────────────────────────────
    def _create_top_chemicals_panel(self, parent, row, col):
        panel = ctk.CTkFrame(parent, corner_radius=12, border_width=1,
                             border_color=self.colors['primary'])
        panel.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")

        title = ctk.CTkLabel(panel, text="📊 Top Chemicals by Stock",
                             font=("Segoe UI", 14, "bold"), anchor="w",
                             text_color=self.colors['primary'])
        title.pack(padx=15, pady=(12, 5), anchor="w")

        self.top_chemicals_container = ctk.CTkFrame(panel, fg_color="transparent")
        self.top_chemicals_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # ─────────────────────────────────────────────
    # RECENT CHECK-INS
    # ─────────────────────────────────────────────
    def _create_recent_checkins_panel(self, parent, row, col):
        panel = ctk.CTkFrame(parent, corner_radius=12, border_width=1,
                             border_color=self.colors['success'])
        panel.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")

        title = ctk.CTkLabel(panel, text="📥 Recent Check-Ins (Last 7 Days)",
                             font=("Segoe UI", 14, "bold"), anchor="w",
                             text_color=self.colors['success'])
        title.pack(padx=15, pady=(12, 5), anchor="w")

        self.recent_checkin_container = ctk.CTkFrame(panel, fg_color="transparent")
        self.recent_checkin_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # ─────────────────────────────────────────────
    # RECENT ISSUES
    # ─────────────────────────────────────────────
    def _create_recent_issues_panel(self, parent, row, col):
        panel = ctk.CTkFrame(parent, corner_radius=12, border_width=1,
                             border_color=self.colors['warning'])
        panel.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")

        title = ctk.CTkLabel(panel, text="📤 Recent Issues (Last 7 Days)",
                             font=("Segoe UI", 14, "bold"), anchor="w",
                             text_color=self.colors['warning'])
        title.pack(padx=15, pady=(12, 5), anchor="w")

        self.recent_issue_container = ctk.CTkFrame(panel, fg_color="transparent")
        self.recent_issue_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # ═══════════════════════════════════════════════
    # DATA LOADING
    # ═══════════════════════════════════════════════
    def load_dashboard_data(self):
        """Load all dashboard data from the database"""
        try:
            self._load_stat_cards()
            self._load_low_stock_alerts()
            self._load_top_chemicals()
            self._load_recent_checkins()
            self._load_recent_issues()
        except Exception as e:
            print(f"Error loading dashboard data: {e}")
            import traceback
            traceback.print_exc()

    def _load_stat_cards(self):
        """Load counts for stat cards"""
        try:
            # Total chemicals
            r = db_manager.fetch_one("SELECT COUNT(*) as c FROM chemicals")
            self._set_stat("total_chemicals", r["c"] if r else 0)

            # Low stock (current stock < min_stock, but > 0)
            low = db_manager.fetch_one("""
                SELECT COUNT(*) as c FROM chemicals c
                WHERE (COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku), 0) -
                       COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku), 0)
                ) < c.min_stock
                AND (COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku), 0) -
                     COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku), 0)
                ) > 0
            """)
            self._set_stat("low_stock", low["c"] if low else 0)

            # Out of stock (current stock <= 0)
            oos = db_manager.fetch_one("""
                SELECT COUNT(*) as c FROM chemicals c
                WHERE (COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku), 0) -
                       COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku), 0)
                ) <= 0
            """)
            self._set_stat("out_of_stock", oos["c"] if oos else 0)

            # Today's check-ins
            tc = db_manager.fetch_one(
                "SELECT COUNT(*) as c FROM checkins WHERE DATE(created_at) = DATE('now')")
            self._set_stat("today_checkins", tc["c"] if tc else 0)

            # Today's issues
            ti = db_manager.fetch_one(
                "SELECT COUNT(*) as c FROM issue_sheet WHERE DATE(checkout_date) = DATE('now')")
            self._set_stat("today_issues", ti["c"] if ti else 0)

            # Total suppliers
            s = db_manager.fetch_one("SELECT COUNT(*) as c FROM suppliers")
            self._set_stat("total_suppliers", s["c"] if s else 0)

        except Exception as e:
            print(f"Error loading stat cards: {e}")

    def _set_stat(self, key, value):
        if key in self.stat_labels:
            self.stat_labels[key].configure(text=str(value))

    def _load_low_stock_alerts(self):
        """Show chemicals that are low or out of stock"""
        if not self.low_stock_container:
            return

        # Clear existing
        for w in self.low_stock_container.winfo_children():
            w.destroy()

        try:
            alerts = db_manager.fetch_all("""
                SELECT c.name, c.unit, c.min_stock,
                    (COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku), 0) -
                     COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku), 0)
                    ) as current_stock
                FROM chemicals c
                WHERE (COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku), 0) -
                       COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku), 0)
                ) < c.min_stock
                ORDER BY current_stock ASC
                LIMIT 8
            """)

            if not alerts:
                lbl = ctk.CTkLabel(self.low_stock_container,
                                   text="✅ All chemicals are adequately stocked!",
                                   font=("Segoe UI", 12),
                                   text_color=self.colors['success'])
                lbl.pack(pady=20)
                return

            for item in alerts:
                stock = item["current_stock"] or 0
                name = item["name"] or ""
                unit = item["unit"] or ""
                min_s = item["min_stock"] or 0

                # Truncate long names
                display_name = name[:28] + "…" if len(name) > 28 else name

                row = ctk.CTkFrame(self.low_stock_container, fg_color="transparent")
                row.pack(fill="x", pady=2)

                if stock <= 0:
                    icon = "🚫"
                    color = self.colors['danger']
                    status = "OUT OF STOCK"
                else:
                    icon = "⚠️"
                    color = self.colors['warning']
                    status = f"{stock} {unit}"

                ctk.CTkLabel(row, text=f"{icon} {display_name}",
                             font=("Segoe UI", 12), anchor="w",
                             text_color=color).pack(side="left", padx=(5, 0))

                ctk.CTkLabel(row, text=status,
                             font=("Segoe UI", 12, "bold"), anchor="e",
                             text_color=color).pack(side="right", padx=(0, 5))

        except Exception as e:
            print(f"Error loading low stock alerts: {e}")

    def _load_top_chemicals(self):
        """Show top 8 chemicals by current stock with visual bars"""
        if not self.top_chemicals_container:
            return

        for w in self.top_chemicals_container.winfo_children():
            w.destroy()

        try:
            chems = db_manager.fetch_all("""
                SELECT c.name, c.unit,
                    (COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku), 0) -
                     COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku), 0)
                    ) as current_stock
                FROM chemicals c
                ORDER BY current_stock DESC
                LIMIT 8
            """)

            if not chems:
                ctk.CTkLabel(self.top_chemicals_container,
                             text="No chemicals found",
                             font=("Segoe UI", 12),
                             text_color=self.colors['text_secondary']).pack(pady=20)
                return

            max_stock = max(float(c["current_stock"] or 0) for c in chems)
            if max_stock == 0:
                max_stock = 1  # avoid division by zero

            bar_colors = ["#3b82f6", "#6366f1", "#8b5cf6", "#a855f7",
                          "#0ea5e9", "#14b8a6", "#10b981", "#22c55e"]

            for i, chem in enumerate(chems):
                stock = float(chem["current_stock"] or 0)
                name = chem["name"] or ""
                unit = chem["unit"] or ""
                display_name = name[:22] + "…" if len(name) > 22 else name

                row = ctk.CTkFrame(self.top_chemicals_container, fg_color="transparent")
                row.pack(fill="x", pady=2)

                ctk.CTkLabel(row, text=display_name, font=("Segoe UI", 11),
                             anchor="w", width=150).pack(side="left", padx=(5, 5))

                # Progress bar
                bar_bg = ctk.CTkFrame(row, height=14, corner_radius=7,
                                      fg_color=("gray85", "gray30"))
                bar_bg.pack(side="left", fill="x", expand=True, padx=2)
                bar_bg.pack_propagate(False)

                pct = stock / max_stock
                color = bar_colors[i % len(bar_colors)]
                bar = ctk.CTkFrame(bar_bg, height=14, corner_radius=7,
                                   fg_color=color)
                bar.place(relx=0, rely=0, relwidth=max(pct, 0.02), relheight=1.0)

                ctk.CTkLabel(row, text=f"{stock:.0f} {unit}",
                             font=("Segoe UI", 11, "bold"), anchor="e",
                             width=80).pack(side="right", padx=(5, 5))

        except Exception as e:
            print(f"Error loading top chemicals: {e}")

    def _load_recent_checkins(self):
        """Show last 7 check-in records"""
        if not self.recent_checkin_container:
            return

        for w in self.recent_checkin_container.winfo_children():
            w.destroy()

        try:
            checkins = db_manager.fetch_all("""
                SELECT name, (can_quantity * no_of_cans) as qty, unit,
                       vendor as supplier, created_at
                FROM checkins
                ORDER BY created_at DESC
                LIMIT 7
            """)

            if not checkins:
                ctk.CTkLabel(self.recent_checkin_container,
                             text="No recent check-ins",
                             font=("Segoe UI", 12),
                             text_color=self.colors['text_secondary']).pack(pady=20)
                return

            # Header row
            hdr = ctk.CTkFrame(self.recent_checkin_container, fg_color="transparent")
            hdr.pack(fill="x", pady=(0, 4))
            for txt, w in [("Chemical", 160), ("Qty", 80), ("Supplier", 120), ("Date", 90)]:
                ctk.CTkLabel(hdr, text=txt, font=("Segoe UI", 11, "bold"),
                             anchor="w", width=w).pack(side="left", padx=2)

            for c in checkins:
                row = ctk.CTkFrame(self.recent_checkin_container, fg_color="transparent")
                row.pack(fill="x", pady=1)

                name = (c["name"] or "")[:22]
                qty = f"{c['qty'] or 0} {c['unit'] or ''}"
                supplier = (c["supplier"] or "")[:16]
                date_str = (c["created_at"] or "")[:10]

                ctk.CTkLabel(row, text=name, font=("Segoe UI", 11),
                             anchor="w", width=160).pack(side="left", padx=2)
                ctk.CTkLabel(row, text=qty, font=("Segoe UI", 11, "bold"),
                             anchor="w", width=80,
                             text_color=self.colors['success']).pack(side="left", padx=2)
                ctk.CTkLabel(row, text=supplier, font=("Segoe UI", 11),
                             anchor="w", width=120).pack(side="left", padx=2)
                ctk.CTkLabel(row, text=date_str, font=("Segoe UI", 11),
                             anchor="w", width=90,
                             text_color=self.colors['text_secondary']).pack(side="left", padx=2)

        except Exception as e:
            print(f"Error loading recent checkins: {e}")

    def _load_recent_issues(self):
        """Show last 7 issue records"""
        if not self.recent_issue_container:
            return

        for w in self.recent_issue_container.winfo_children():
            w.destroy()

        try:
            issues = db_manager.fetch_all("""
                SELECT name, (quantity * no_of_cans) as qty, unit,
                       line_name, checkout_date
                FROM issue_sheet
                ORDER BY checkout_date DESC
                LIMIT 7
            """)

            if not issues:
                ctk.CTkLabel(self.recent_issue_container,
                             text="No recent issues",
                             font=("Segoe UI", 12),
                             text_color=self.colors['text_secondary']).pack(pady=20)
                return

            # Header row
            hdr = ctk.CTkFrame(self.recent_issue_container, fg_color="transparent")
            hdr.pack(fill="x", pady=(0, 4))
            for txt, w in [("Chemical", 160), ("Qty", 80), ("Line", 120), ("Date", 90)]:
                ctk.CTkLabel(hdr, text=txt, font=("Segoe UI", 11, "bold"),
                             anchor="w", width=w).pack(side="left", padx=2)

            for iss in issues:
                row = ctk.CTkFrame(self.recent_issue_container, fg_color="transparent")
                row.pack(fill="x", pady=1)

                name = (iss["name"] or "")[:22]
                qty = f"{iss['qty'] or 0} {iss['unit'] or ''}"
                line = (iss["line_name"] or "")[:16]
                date_str = (iss["checkout_date"] or "")[:10]

                ctk.CTkLabel(row, text=name, font=("Segoe UI", 11),
                             anchor="w", width=160).pack(side="left", padx=2)
                ctk.CTkLabel(row, text=qty, font=("Segoe UI", 11, "bold"),
                             anchor="w", width=80,
                             text_color=self.colors['warning']).pack(side="left", padx=2)
                ctk.CTkLabel(row, text=line, font=("Segoe UI", 11),
                             anchor="w", width=120).pack(side="left", padx=2)
                ctk.CTkLabel(row, text=date_str, font=("Segoe UI", 11),
                             anchor="w", width=90,
                             text_color=self.colors['text_secondary']).pack(side="left", padx=2)

        except Exception as e:
            print(f"Error loading recent issues: {e}")

    # ─────────────────────────────────────────────
    def show(self):
        """Show the dashboard page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            self.load_dashboard_data()

    def hide(self):
        """Hide the dashboard page"""
        if self.frame:
            self.frame.pack_forget()