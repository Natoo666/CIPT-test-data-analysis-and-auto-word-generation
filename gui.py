import os
import threading
import json

os.environ.setdefault("MPLBACKEND", "Agg")

import customtkinter as ctk
from tkinter import filedialog, messagebox

from main import run_pipeline

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "gui_config.json")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Data Processing GUI")
        self.geometry("900x820")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(17, weight=1)

        self.input_var = ctk.StringVar(value=r"C:\Users\OMEN\Desktop\数据处理\3组")
        self.output_var = ctk.StringVar(value=r"F:\科研实训\output_3_test_for_gui_1")
        self.word_var = ctk.StringVar(value=r"F:\科研实训\generated_report_with_gui_1.docx")
        self.measure_times_var = ctk.StringVar(value="3")
        self.column_number_var = ctk.StringVar(value="24")
        self.row_number_var = ctk.StringVar(value="8")
        self.points_var = ctk.StringVar(value="1")
        self.column_arrangement_var = ctk.StringVar(value="按压,重复,按压,重复")
        self.r_t0_var = ctk.StringVar(value="20.0")
        self.delta_r_t_var = ctk.StringVar(value="15.0")
        self.r_b0_var = ctk.StringVar(value="1.0")
        self.delta_r_b_var = ctk.StringVar(value="1.0")
        self.ra_low0_var = ctk.StringVar(value="260.0")
        self.delta_ra_low_var = ctk.StringVar(value="200.0")
        self.ra_high0_var = ctk.StringVar(value="500.0")
        self.delta_ra_high_var = ctk.StringVar(value="500.0")

        self._load_config()
        self._build_form()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_form(self):
        row = 0
        ctk.CTkLabel(self, text="Input folder").grid(row=row, column=0, padx=12, pady=8, sticky="w")
        ctk.CTkEntry(self, textvariable=self.input_var).grid(row=row, column=1, padx=12, pady=8, sticky="ew")
        ctk.CTkButton(self, text="Browse", command=self._browse_input).grid(row=row, column=2, padx=12, pady=8)

        row += 1
        ctk.CTkLabel(self, text="Output folder").grid(row=row, column=0, padx=12, pady=8, sticky="w")
        ctk.CTkEntry(self, textvariable=self.output_var).grid(row=row, column=1, padx=12, pady=8, sticky="ew")
        ctk.CTkButton(self, text="Browse", command=self._browse_output).grid(row=row, column=2, padx=12, pady=8)

        row += 1
        ctk.CTkLabel(self, text="Word report path").grid(row=row, column=0, padx=12, pady=8, sticky="w")
        ctk.CTkEntry(self, textvariable=self.word_var).grid(row=row, column=1, padx=12, pady=8, sticky="ew")
        ctk.CTkButton(self, text="Save as", command=self._browse_word).grid(row=row, column=2, padx=12, pady=8)

        row += 1
        ctk.CTkLabel(self, text="Measure times").grid(row=row, column=0, padx=12, pady=8, sticky="w")
        ctk.CTkEntry(self, textvariable=self.measure_times_var).grid(row=row, column=1, padx=12, pady=8, sticky="ew")

        row += 1
        ctk.CTkLabel(self, text="Column number").grid(row=row, column=0, padx=12, pady=8, sticky="w")
        ctk.CTkEntry(self, textvariable=self.column_number_var).grid(row=row, column=1, padx=12, pady=8, sticky="ew")

        row += 1
        ctk.CTkLabel(self, text="Row number").grid(row=row, column=0, padx=12, pady=8, sticky="w")
        ctk.CTkEntry(self, textvariable=self.row_number_var).grid(row=row, column=1, padx=12, pady=8, sticky="ew")

        row += 1
        ctk.CTkLabel(self, text="Points (comma separated)").grid(row=row, column=0, padx=12, pady=8, sticky="w")
        ctk.CTkEntry(self, textvariable=self.points_var).grid(row=row, column=1, padx=12, pady=8, sticky="ew")

        row += 1
        ctk.CTkLabel(self, text="Column arrangement (comma separated)").grid(row=row, column=0, padx=12, pady=8, sticky="w")
        ctk.CTkEntry(self, textvariable=self.column_arrangement_var).grid(row=row, column=1, padx=12, pady=8, sticky="ew")

        row += 1
        ctk.CTkLabel(self, text="RA fitting 参数").grid(row=row, column=0, padx=12, pady=(12, 4), sticky="w")

        row += 1
        param_frame = ctk.CTkFrame(self)
        param_frame.grid(row=row, column=0, columnspan=3, padx=12, pady=8, sticky="ew")
        param_frame.grid_columnconfigure(1, weight=1, uniform="param")
        param_frame.grid_columnconfigure(3, weight=1, uniform="param")

        ctk.CTkLabel(param_frame, text="R_t0", width=90, anchor="w").grid(row=0, column=0, padx=8, pady=6, sticky="w")
        ctk.CTkEntry(param_frame, textvariable=self.r_t0_var, width=160).grid(row=0, column=1, padx=8, pady=6, sticky="ew")
        ctk.CTkLabel(param_frame, text="delta_R_t", width=90, anchor="w").grid(row=0, column=2, padx=8, pady=6, sticky="w")
        ctk.CTkEntry(param_frame, textvariable=self.delta_r_t_var, width=160).grid(row=0, column=3, padx=8, pady=6, sticky="ew")

        ctk.CTkLabel(param_frame, text="R_b0", width=90, anchor="w").grid(row=1, column=0, padx=8, pady=6, sticky="w")
        ctk.CTkEntry(param_frame, textvariable=self.r_b0_var, width=160).grid(row=1, column=1, padx=8, pady=6, sticky="ew")
        ctk.CTkLabel(param_frame, text="delta_R_b", width=90, anchor="w").grid(row=1, column=2, padx=8, pady=6, sticky="w")
        ctk.CTkEntry(param_frame, textvariable=self.delta_r_b_var, width=160).grid(row=1, column=3, padx=8, pady=6, sticky="ew")

        ctk.CTkLabel(param_frame, text="RA_low0", width=90, anchor="w").grid(row=2, column=0, padx=8, pady=6, sticky="w")
        ctk.CTkEntry(param_frame, textvariable=self.ra_low0_var, width=160).grid(row=2, column=1, padx=8, pady=6, sticky="ew")
        ctk.CTkLabel(param_frame, text="delta_RA_low", width=90, anchor="w").grid(row=2, column=2, padx=8, pady=6, sticky="w")
        ctk.CTkEntry(param_frame, textvariable=self.delta_ra_low_var, width=160).grid(row=2, column=3, padx=8, pady=6, sticky="ew")

        ctk.CTkLabel(param_frame, text="RA_high0", width=90, anchor="w").grid(row=3, column=0, padx=8, pady=6, sticky="w")
        ctk.CTkEntry(param_frame, textvariable=self.ra_high0_var, width=160).grid(row=3, column=1, padx=8, pady=6, sticky="ew")
        ctk.CTkLabel(param_frame, text="delta_RA_high", width=90, anchor="w").grid(row=3, column=2, padx=8, pady=6, sticky="w")
        ctk.CTkEntry(param_frame, textvariable=self.delta_ra_high_var, width=160).grid(row=3, column=3, padx=8, pady=6, sticky="ew")

        row += 1
        self.run_button = ctk.CTkButton(self, text="Run", command=self._start_run)
        self.run_button.grid(row=row, column=1, padx=12, pady=12, sticky="e")

        row += 1
        ctk.CTkLabel(self, text="Log").grid(row=row, column=0, padx=12, pady=8, sticky="w")
        self.log_box = ctk.CTkTextbox(self, height=200)
        self.log_box.grid(row=row, column=0, columnspan=3, padx=12, pady=8, sticky="nsew")
        self.log_box.configure(state="disabled")

    def _browse_input(self):
        path = filedialog.askdirectory()
        if path:
            self.input_var.set(path)

    def _browse_output(self):
        path = filedialog.askdirectory()
        if path:
            self.output_var.set(path)

    def _browse_word(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".docx",
            filetypes=[("Word Document", "*.docx")],
        )
        if path:
            self.word_var.set(path)

    def _log(self, message):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _start_run(self):
        self.run_button.configure(state="disabled")
        self._log("Starting...")
        self._save_config()
        thread = threading.Thread(target=self._run_pipeline, daemon=True)
        thread.start()

    def _run_pipeline(self):
        try:
            input_folder = self.input_var.get().strip()
            output_folder = self.output_var.get().strip()
            word_path = self.word_var.get().strip()
            measure_times = int(self.measure_times_var.get().strip())
            column_number = int(self.column_number_var.get().strip())
            row_number = int(self.row_number_var.get().strip())
            points = [int(x.strip()) for x in self.points_var.get().split(",") if x.strip()]
            column_arrangement = [x.strip() for x in self.column_arrangement_var.get().split(",") if x.strip()]
            ra_params = {
                "R_t0": float(self.r_t0_var.get().strip()),
                "delta_R_t": float(self.delta_r_t_var.get().strip()),
                "R_b0": float(self.r_b0_var.get().strip()),
                "delta_R_b": float(self.delta_r_b_var.get().strip()),
                "RA_low0_val": float(self.ra_low0_var.get().strip()),
                "delta_RA_low": float(self.delta_ra_low_var.get().strip()),
                "RA_high0_val": float(self.ra_high0_var.get().strip()),
                "delta_RA_high": float(self.delta_ra_high_var.get().strip()),
            }

            if not os.path.isdir(input_folder):
                raise ValueError("Input folder does not exist.")
            if not output_folder:
                raise ValueError("Output folder is required.")
            if not word_path:
                raise ValueError("Word report path is required.")
            if not points:
                raise ValueError("Points list cannot be empty.")
            if len(column_arrangement) < 2:
                raise ValueError("Column arrangement must have at least two items.")

            result_path = run_pipeline(
                input_folder=input_folder,
                output_folder=output_folder,
                word_path=word_path,
                measure_times=measure_times,
                column_number=column_number,
                row_number=row_number,
                points=points,
                column_arrangement=column_arrangement,
                ra_params=ra_params,
            )
            self.after(0, lambda: self._log(f"Done. Word saved: {result_path}"))
            self.after(0, lambda: messagebox.showinfo("Finished", f"Saved: {result_path}"))
        except Exception as exc:
            msg = str(exc)
            self.after(0, lambda: self._log(f"Error: {msg}"))
            self.after(0, lambda: messagebox.showerror("Error", msg))
        finally:
            self.after(0, lambda: self.run_button.configure(state="normal"))

    def _load_config(self):
        if not os.path.isfile(CONFIG_PATH):
            return
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except Exception:
            return

        mapping = {
            "input_folder": self.input_var,
            "output_folder": self.output_var,
            "word_path": self.word_var,
            "measure_times": self.measure_times_var,
            "column_number": self.column_number_var,
            "row_number": self.row_number_var,
            "points": self.points_var,
            "column_arrangement": self.column_arrangement_var,
            "R_t0": self.r_t0_var,
            "delta_R_t": self.delta_r_t_var,
            "R_b0": self.r_b0_var,
            "delta_R_b": self.delta_r_b_var,
            "RA_low0_val": self.ra_low0_var,
            "delta_RA_low": self.delta_ra_low_var,
            "RA_high0_val": self.ra_high0_var,
            "delta_RA_high": self.delta_ra_high_var,
        }

        for key, var in mapping.items():
            value = data.get(key)
            if value is not None:
                var.set(str(value))

    def _save_config(self):
        data = {
            "input_folder": self.input_var.get().strip(),
            "output_folder": self.output_var.get().strip(),
            "word_path": self.word_var.get().strip(),
            "measure_times": self.measure_times_var.get().strip(),
            "column_number": self.column_number_var.get().strip(),
            "row_number": self.row_number_var.get().strip(),
            "points": self.points_var.get().strip(),
            "column_arrangement": self.column_arrangement_var.get().strip(),
            "R_t0": self.r_t0_var.get().strip(),
            "delta_R_t": self.delta_r_t_var.get().strip(),
            "R_b0": self.r_b0_var.get().strip(),
            "delta_R_b": self.delta_r_b_var.get().strip(),
            "RA_low0_val": self.ra_low0_var.get().strip(),
            "delta_RA_low": self.delta_ra_low_var.get().strip(),
            "RA_high0_val": self.ra_high0_var.get().strip(),
            "delta_RA_high": self.delta_ra_high_var.get().strip(),
        }
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as handle:
                json.dump(data, handle, ensure_ascii=True, indent=2)
        except Exception:
            pass

    def _on_close(self):
        self._save_config()
        self.destroy()


if __name__ == "__main__":
    app = App()
    app.mainloop()

