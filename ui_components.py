import tkinter as tk
from tkinter import ttk, messagebox

class WicketDialog(tk.Toplevel):
    """A dialog window for capturing details of a wicket."""
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Wicket Details")
        self.transient(parent)
        self.grab_set()
        self.result = None

        self.geometry("300x200")

        ttk.Label(self, text="Dismissal Type:").pack(pady=(10, 2))
        self.dismissal_var = tk.StringVar()
        dismissals = ["Bowled", "Caught", "LBW", "Run Out", "Stumped"]
        ttk.OptionMenu(self, self.dismissal_var, dismissals[0], *dismissals).pack(pady=2)

        ttk.Label(self, text="Batter Out:").pack(pady=(10, 2))
        self.batter_var = tk.StringVar()
        striker_name = parent.state['striker'].get('name', 'Striker')
        nonstriker_name = parent.state['nonStriker'].get('name', 'Non-Striker')
        ttk.Radiobutton(self, text=striker_name, variable=self.batter_var, value='striker').pack(anchor='w', padx=20)
        ttk.Radiobutton(self, text=nonstriker_name, variable=self.batter_var, value='nonStriker').pack(anchor='w', padx=20)
        self.batter_var.set('striker')

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Confirm", command=self.on_confirm).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side='left', padx=10)

    def on_confirm(self):
        dismissal = self.dismissal_var.get()
        batter_key = self.batter_var.get()

        if not dismissal or not batter_key:
            messagebox.showerror("Error", "Please select all options.", parent=self)
            return

        self.result = {"dismissal_type": dismissal, "batter_out_key": batter_key}
        self.destroy()

class ExtraRunsDialog(tk.Toplevel):
    """A dialog for capturing extra runs from a Wide or No Ball."""
    def __init__(self, parent, extra_type):
        super().__init__(parent)
        self.transient(parent)
        self.grab_set()
        self.result = None
        self.extra_type = extra_type.capitalize()

        self.title(f"{self.extra_type} - Extra Runs")
        self.geometry("300x200")

        ttk.Label(self, text=f"Base run for {self.extra_type}: 1").pack(pady=(10, 2))

        # Frame for additional runs
        runs_frame = ttk.Frame(self)
        runs_frame.pack(pady=10)

        ttk.Label(runs_frame, text="Additional runs (off bat/byes):").grid(row=0, column=0, padx=5)
        self.runs_var = tk.IntVar(value=0)
        ttk.Spinbox(runs_frame, from_=0, to=6, textvariable=self.runs_var, width=5).grid(row=0, column=1, padx=5)

        # Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Confirm", command=self.on_confirm).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side='left', padx=10)

    def on_confirm(self):
        additional_runs = self.runs_var.get()
        
        self.result = {
            "kind": self.extra_type.lower(),
            "additional_runs": additional_runs
        }
        self.destroy()