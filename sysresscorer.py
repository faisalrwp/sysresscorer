import os
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

SETTINGS_FILE = "settings.json"
DEFAULT_SETTINGS = {
    "theme": "flatly",
    "weights": {"V": 0.34, "H": 0.33, "T": 0.33}
}

class ResilienceApp:
    def __init__(self, master):
        self.master = master
        self.load_settings()

        self.style = tb.Style(theme=self.settings["theme"])
        self.master.title("Resilience Score Calculator")
        self.master.geometry("1200x700")

        self.build_all()

    # =====================================================
    # BUILD ALL UI (Called after theme change)
    # =====================================================
    def build_all(self):
        # Clear window when theme changes
        for w in self.master.winfo_children():
            w.destroy()

        # Notebook
        self.notebook = ttk.Notebook(self.master)
        self.notebook.pack(fill="both", expand=True)

        # Variables
        self.alpha_v = tk.DoubleVar(value=self.settings["weights"]["V"])
        self.alpha_h = tk.DoubleVar(value=self.settings["weights"]["H"])
        self.alpha_t = tk.DoubleVar(value=self.settings["weights"]["T"])
        self.remaining_var = tk.DoubleVar()
        self.update_remaining()

        self.rows = []
        self.csv_path = tk.StringVar()
        self.graph_type_var = tk.StringVar(value="Line")
        self.theme_var = tk.StringVar(value=self.settings["theme"])

        # Build all tabs again
        self.build_main_tab()
        self.build_graph_tab()
        self.build_settings_tab()
        self.build_info_tab()

    # =====================================================
    # SETTINGS LOAD/SAVE
    # =====================================================
    def load_settings(self):
        if not os.path.exists(SETTINGS_FILE):
            self.settings = DEFAULT_SETTINGS.copy()
            self.save_settings()
        else:
            try:
                with open(SETTINGS_FILE, "r") as f:
                    self.settings = json.load(f)
            except:
                self.settings = DEFAULT_SETTINGS.copy()

    def save_settings(self):
        with open(SETTINGS_FILE, "w") as f:
            json.dump(self.settings, f, indent=4)

    # =====================================================
    # MAIN TAB
    # =====================================================
    def build_main_tab(self):
        self.main_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.main_tab, text="Main")

        # Formula
        formula_frame = ttk.Labelframe(self.main_tab, text="Resilience Score Formula")
        formula_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(formula_frame, text="S = 1 - (αV * V + αH * H + αT * T)", font=("Segoe UI", 12)).pack()

        # Slider frame
        slider_frame = ttk.Labelframe(self.main_tab, text="Weight Sliders (Sum must = 1)")
        slider_frame.pack(fill="x", padx=10, pady=10)
        self.create_slider(slider_frame, "αV", self.alpha_v)
        self.create_slider(slider_frame, "αH", self.alpha_h)
        self.create_slider(slider_frame, "αT", self.alpha_t)

        ttk.Label(slider_frame, text="Remaining to 1:").pack(side="left", padx=5)
        ttk.Label(slider_frame, textvariable=self.remaining_var).pack(side="left")

        # CSV
        csv_frame = ttk.Labelframe(self.main_tab, text="CSV Input")
        csv_frame.pack(fill="x", padx=10, pady=10)
        ttk.Entry(csv_frame, textvariable=self.csv_path, width=80, state="readonly").pack(side="left")
        ttk.Button(csv_frame, text="Load CSV", bootstyle="success", command=self.load_csv).pack(side="left", padx=5)

        # Manual Input
        manual_frame = ttk.Labelframe(self.main_tab, text="Manual Input")
        manual_frame.pack(fill="x", padx=10, pady=10)

        self.manual_table = ttk.Treeview(manual_frame, columns=("V","H","T"), show="headings", height=5)
        self.manual_table.heading("V", text="V")
        self.manual_table.heading("H", text="H")
        self.manual_table.heading("T", text="T")
        self.manual_table.pack(side="left", fill="x", expand=True)

        btn_frame = ttk.Frame(manual_frame)
        btn_frame.pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Add Row", bootstyle="primary", command=self.add_manual_row).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="Remove Row", bootstyle="danger", command=self.remove_manual_row).pack(fill="x", pady=2)

        # Process button
        self.btn_process = ttk.Button(self.main_tab, text="Process", bootstyle="info", command=self.process)
        self.btn_process.pack(pady=10)
        self.update_process_button_state()

    def create_slider(self, parent, text, var):
        frame = ttk.Frame(parent)
        frame.pack(fill="x", pady=2)
        ttk.Label(frame, text=text).pack(side="left")
        ttk.Scale(frame, from_=0, to=1, variable=var, orient="horizontal",
                  command=lambda e: self.on_slider_change()).pack(side="left", fill="x", expand=True, padx=5)
        ttk.Entry(frame, width=5, textvariable=var).pack(side="left", padx=5)

    # =====================================================
    # SLIDER LOGIC
    # =====================================================
    def on_slider_change(self):
        total = self.alpha_v.get() + self.alpha_h.get() + self.alpha_t.get()
        if total > 1:
            self.alpha_t.set(self.alpha_t.get() - (total - 1))
        self.update_remaining()
        self.update_process_button_state()

    def update_remaining(self):
        self.remaining_var.set(round(1 - (self.alpha_v.get() + self.alpha_h.get() + self.alpha_t.get()), 3))

    def update_process_button_state(self):
        total = round(self.alpha_v.get() + self.alpha_h.get() + self.alpha_t.get(), 3)
        self.btn_process.config(state=NORMAL if total == 1 else DISABLED)

    # =====================================================
    # CSV AND MANUAL PROCESS
    # =====================================================
    def load_csv(self):
        file = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not file:
            return
        self.csv_path.set(file)
        if not PANDAS_AVAILABLE:
            messagebox.showerror("Missing Pandas", "Install pandas to load CSV preview.")
            return
        try:
            df = pd.read_csv(file)
            cols = [c.lower() for c in df.columns]
            for needed in ["v","h","t"]:
                if needed not in cols:
                    messagebox.showerror("Error", f"CSV missing required column: {needed.upper()}")
                    return
            self.manual_table.delete(*self.manual_table.get_children())
            for _, row in df.iterrows():
                self.manual_table.insert("", "end",
                    values=(row[df.columns[cols.index("v")]],
                            row[df.columns[cols.index("h")]],
                            row[df.columns[cols.index("t")]]))
            messagebox.showinfo("CSV Loaded", "CSV loaded into preview table.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def add_manual_row(self):
        self.manual_table.insert("", "end", values=(0.0, 0.0, 0.0))

    def remove_manual_row(self):
        for item in self.manual_table.selection():
            self.manual_table.delete(item)

    def process(self):
        if self.csv_path.get():
            self.process_csv()
        elif self.manual_table.get_children():
            self.process_manual()
        else:
            messagebox.showerror("No Data", "Provide CSV or Manual rows.")

    def process_manual(self):
        self.rows = []
        for iid in self.manual_table.get_children():
            v, h, t = self.manual_table.item(iid)["values"]
            score = 1 - (self.alpha_v.get()*v + self.alpha_h.get()*h + self.alpha_t.get()*t)
            self.rows.append({
                "V": v, "H": h, "T": t,
                "WV": self.alpha_v.get(),
                "WH": self.alpha_h.get(),
                "WT": self.alpha_t.get(),
                "RES-SCORE": round(score, 3)
            })
        messagebox.showinfo("Processed", "Manual rows processed.")
        self.update_graph(self.rows)

    def process_csv(self):
        if not PANDAS_AVAILABLE:
            messagebox.showerror("Missing Pandas", "Install pandas to process CSV.")
            return
        try:
            df = pd.read_csv(self.csv_path.get())
            cols = [c.lower() for c in df.columns]
            for needed in ["v","h","t"]:
                if needed not in cols:
                    messagebox.showerror("Error", f"CSV missing required column: {needed.upper()}")
                    return

            Vcol = df.columns[cols.index("v")]
            Hcol = df.columns[cols.index("h")]
            Tcol = df.columns[cols.index("t")]

            df["WV"] = self.alpha_v.get()
            df["WH"] = self.alpha_h.get()
            df["WT"] = self.alpha_t.get()
            df["RES-SCORE"] = 1 - (df["WV"]*df[Vcol] + df["WH"]*df[Hcol] + df["WT"]*df[Tcol])

            out = self.csv_path.get().replace(".csv", "_resscore.csv")
            df.to_csv(out, index=False)

            self.rows = df.to_dict("records")
            messagebox.showinfo("Processed", f"Saved: {out}")
            self.update_graph(self.rows)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # =====================================================
    # GRAPH TAB
    # =====================================================
    def build_graph_tab(self):
        self.graph_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.graph_tab, text="Graph")

        control = ttk.Frame(self.graph_tab)
        control.pack(fill="x")
        ttk.Label(control, text="Graph Type:").pack(side="left")
        cb = ttk.Combobox(control, textvariable=self.graph_type_var,
                          values=["Line","Bar","Scatter"], state="readonly")
        cb.pack(side="left", padx=5)
        cb.bind("<<ComboboxSelected>>", lambda e: self.update_graph(self.rows))

        self.graph_container = ttk.Frame(self.graph_tab)
        self.graph_container.pack(fill="both", expand=True)

    def update_graph(self, rows=None):
        for w in self.graph_container.winfo_children():
            w.destroy()
        if not rows:
            ttk.Label(self.graph_container, text="No Data").pack()
            return
        fig = Figure(figsize=(12,6), dpi=100)
        ax = fig.add_subplot(111)
        data = [r["RES-SCORE"] for r in rows]
        t = self.graph_type_var.get()
        if t=="Line": ax.plot(data, marker="o")
        if t=="Bar": ax.bar(range(len(data)), data)
        if t=="Scatter": ax.scatter(range(len(data)), data)
        ax.set_title(t + " Graph")
        ax.grid(True)
        canvas = FigureCanvasTkAgg(fig, master=self.graph_container)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # =====================================================
    # SETTINGS TAB
    # =====================================================
    def build_settings_tab(self):
        self.settings_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.settings_tab, text="Settings")

        ttk.Label(self.settings_tab, text="Select Theme:").pack(padx=10, pady=10)

        self.theme_cb = ttk.Combobox(self.settings_tab,
                                     values=self.style.theme_names(),
                                     state="readonly",
                                     textvariable=self.theme_var)
        self.theme_cb.pack()
        self.theme_cb.bind("<<ComboboxSelected>>", self.change_theme)

        # Preview area
        preview = ttk.Labelframe(self.settings_tab, text="Preview")
        preview.pack(fill="x", padx=10, pady=20)
        ttk.Button(preview, text="Primary", bootstyle="primary").pack(side="left", padx=5)
        ttk.Button(preview, text="Success", bootstyle="success").pack(side="left", padx=5)
        ttk.Entry(preview).pack(side="left", padx=5)
        ttk.Scale(preview, from_=0, to=1).pack(side="left", padx=5)

    # =====================================================
    # THEME SWITCH — CLEAN & CORRECT
    # =====================================================
    def change_theme(self, event=None):
        theme = self.theme_var.get()
        self.style.theme_use(theme)
        self.settings["theme"] = theme
        self.save_settings()

        # FULL UI rebuild so every widget receives new theme colors
        self.build_all()

    # =====================================================
    # INFO TAB
    # =====================================================
    def build_info_tab(self):
        self.info_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.info_tab, text="Info")
        text = tk.Text(self.info_tab, wrap="word")
        text.pack(fill="both", expand=True)
        text.insert("1.0",
            "V = Probability of compromise (0-1)\n"
            "H = Hygiene score (0-1)\n"
            "T = Telemetry score (0-1)\n\n"
            "RES-SCORE = 1 - (αV*V + αH*H + αT*T)\n"
        )
        text.config(state="disabled")


# =====================================================
# RUN APPLICATION
# =====================================================
if __name__ == "__main__":
    root = tb.Window()
    app = ResilienceApp(root)
    root.mainloop()
