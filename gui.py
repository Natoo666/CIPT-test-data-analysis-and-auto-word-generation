import os
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox

from main import run_pipeline


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Data Processing GUI")
        self.geometry("900x620")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(9, weight=1)

        self.input_var = ctk.StringVar(value=r"C:\Users\OMEN\Desktop\数据处理\3组")
        self.output_var = ctk.StringVar(value=r"F:\科研实训\output_3_test_for_gui_1")
        self.word_var = ctk.StringVar(value=r"F:\科研实训\generated_report_with_gui_1.docx")
        self.measure_times_var = ctk.StringVar(value="3")
        self.column_number_var = ctk.StringVar(value="24")
        self.row_number_var = ctk.StringVar(value="8")
        self.points_var = ctk.StringVar(value="1")
        self.column_arrangement_var = ctk.StringVar(value="按压,重复,按压,重复")

        self._build_form()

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
            )
            self.after(0, lambda: self._log(f"Done. Word saved: {result_path}"))
            self.after(0, lambda: messagebox.showinfo("Finished", f"Saved: {result_path}"))
        except Exception as exc:
            self.after(0, lambda: self._log(f"Error: {exc}"))
            self.after(0, lambda: messagebox.showerror("Error", str(exc)))
        finally:
            self.after(0, lambda: self.run_button.configure(state="normal"))


if __name__ == "__main__":
    app = App()
    app.mainloop()
