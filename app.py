import os
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


def find_soffice():
    for candidate in ("soffice", "libreoffice"):
        path = shutil.which(candidate)
        if path:
            return path
    return None


def list_printers():
    try:
        output = subprocess.check_output(["lpstat", "-p"], text=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        return []

    printers = []
    for line in output.splitlines():
        if line.startswith("printer "):
            parts = line.split()
            if len(parts) >= 2:
                printers.append(parts[1])
    return printers


def print_word_files(printer, files, status_callback):
    soffice = find_soffice()
    if not soffice:
        status_callback("Không tìm thấy LibreOffice (soffice). Cài LibreOffice để in file Word.\n")
        return

    for path in files:
        status_callback(f"Đang in: {path}\n")
        try:
            subprocess.run(
                [soffice, "--headless", "--pt", printer, path],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            status_callback(f"✅ In xong: {os.path.basename(path)}\n")
        except subprocess.CalledProcessError as exc:
            status_callback(
                f"❌ Lỗi khi in {os.path.basename(path)}: {exc.stderr.strip()}\n"
            )


class WordBatchPrinterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Batch Print Word Files")
        self.geometry("720x480")

        self.selected_files = []
        self.printers = list_printers()

        self._build_ui()

    def _build_ui(self):
        header = tk.Label(
            self,
            text="Ứng dụng in nhiều file Word",
            font=("Arial", 16, "bold"),
        )
        header.pack(pady=10)

        actions_frame = tk.Frame(self)
        actions_frame.pack(fill=tk.X, padx=20)

        select_button = tk.Button(
            actions_frame, text="Chọn file Word", command=self.select_files
        )
        select_button.pack(side=tk.LEFT)

        clear_button = tk.Button(actions_frame, text="Xóa danh sách", command=self.clear_files)
        clear_button.pack(side=tk.LEFT, padx=10)

        printer_frame = tk.Frame(self)
        printer_frame.pack(fill=tk.X, padx=20, pady=10)

        printer_label = tk.Label(printer_frame, text="Chọn máy in:")
        printer_label.pack(side=tk.LEFT)

        self.printer_var = tk.StringVar()
        self.printer_combo = ttk.Combobox(
            printer_frame,
            textvariable=self.printer_var,
            values=self.printers,
            state="readonly",
            width=40,
        )
        if self.printers:
            self.printer_combo.current(0)
        self.printer_combo.pack(side=tk.LEFT, padx=10)

        refresh_button = tk.Button(printer_frame, text="Làm mới", command=self.refresh_printers)
        refresh_button.pack(side=tk.LEFT)

        list_frame = tk.Frame(self)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.file_listbox = tk.Listbox(list_frame, height=10)
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL)
        scrollbar.config(command=self.file_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.file_listbox.config(yscrollcommand=scrollbar.set)

        print_button = tk.Button(self, text="In hàng loạt", command=self.start_print)
        print_button.pack(pady=10)

        status_label = tk.Label(self, text="Trạng thái:")
        status_label.pack(anchor="w", padx=20)

        self.status_text = tk.Text(self, height=6)
        self.status_text.pack(fill=tk.BOTH, padx=20, pady=(0, 20))

    def select_files(self):
        files = filedialog.askopenfilenames(
            title="Chọn file Word",
            filetypes=[("Word files", "*.docx *.doc"), ("All files", "*.*")],
        )
        if files:
            for file_path in files:
                if file_path not in self.selected_files:
                    self.selected_files.append(file_path)
                    self.file_listbox.insert(tk.END, file_path)

    def clear_files(self):
        self.selected_files = []
        self.file_listbox.delete(0, tk.END)

    def refresh_printers(self):
        self.printers = list_printers()
        self.printer_combo["values"] = self.printers
        if self.printers:
            self.printer_combo.current(0)
        else:
            self.printer_var.set("")
            messagebox.showwarning("Không có máy in", "Không tìm thấy máy in nào.")

    def start_print(self):
        if not self.selected_files:
            messagebox.showwarning("Thiếu file", "Vui lòng chọn ít nhất một file Word.")
            return
        printer = self.printer_var.get()
        if not printer:
            messagebox.showwarning("Thiếu máy in", "Vui lòng chọn máy in.")
            return

        self.status_text.insert(tk.END, f"Bắt đầu in {len(self.selected_files)} file...\n")
        thread = threading.Thread(
            target=print_word_files,
            args=(printer, list(self.selected_files), self._append_status),
            daemon=True,
        )
        thread.start()

    def _append_status(self, message):
        self.status_text.insert(tk.END, message)
        self.status_text.see(tk.END)


if __name__ == "__main__":
    app = WordBatchPrinterApp()
    app.mainloop()
