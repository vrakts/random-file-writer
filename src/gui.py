import tkinter as tk
from tkinter import ttk, messagebox
import threading
from pathlib import Path

from drive_utils import get_available_drives
from writer import FileWriter
from logger import log_queue


class App:

    def __init__(self, root):

        self.root = root
        self.root.title("Random File Writer v1.0.0")

        self.writer = None
        self.thread = None
        self.current_drive = None

        self.build_ui()

        self.update_log()
        self.update_delete_button()

    def build_ui(self):

        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Drive").grid(row=0, column=0, sticky="w")

        self.drive_combo = ttk.Combobox(frame, width=30)
        self.drive_combo.grid(row=0, column=1)

        drives = get_available_drives()

        self.drive_map = {}

        values = []

        for drive, label in drives:
            text = f"{drive} ({label})"
            values.append(text)
            self.drive_map[text] = drive

        self.drive_combo["values"] = values

        ttk.Label(frame, text="Files").grid(row=1, column=0, sticky="w")

        self.file_entry = ttk.Entry(frame)
        self.file_entry.insert(0, "10000")
        self.file_entry.grid(row=1, column=1)

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)

        self.start_btn = ttk.Button(btn_frame, text="Start", command=self.start)
        self.start_btn.pack(side="left", padx=5)

        self.stop_btn = ttk.Button(btn_frame, text="Stop", command=self.stop)
        self.stop_btn.pack(side="left", padx=5)

        self.delete_btn = ttk.Button(btn_frame, text="Delete Test Files", command=self.delete_files)
        self.delete_btn.pack(side="left", padx=5)

        stats_frame = ttk.Frame(frame)
        stats_frame.grid(row=3, column=0, columnspan=2)

        self.speed_label = ttk.Label(stats_frame, text="Speed: 0 MB/s")
        self.speed_label.pack()

        self.files_label = ttk.Label(stats_frame, text="Files written: 0")
        self.files_label.pack()

        self.data_label = ttk.Label(stats_frame, text="Data written: 0 MB")
        self.data_label.pack()

        self.log_box = tk.Listbox(frame, height=15, width=60)
        self.log_box.grid(row=4, column=0, columnspan=2)

    def start(self):

        selection = self.drive_combo.get()

        if not selection:
            messagebox.showwarning("Warning", "Select a drive")
            return

        drive = self.drive_map[selection]

        self.current_drive = drive

        max_files = self.file_entry.get()

        self.writer = FileWriter(drive, max_files)

        self.thread = threading.Thread(target=self.writer.run, daemon=True)
        self.thread.start()

        self.start_btn.config(state="disabled")
        self.delete_btn.config(state="disabled")

        self.log_box.insert(tk.END, "Started writing files")

    def stop(self):

        if self.writer:
            self.writer.stop()

        self.start_btn.config(state="normal")

    def delete_files(self):

        if not self.current_drive:
            selection = self.drive_combo.get()
            if not selection:
                return
            self.current_drive = self.drive_map[selection]

        writer = FileWriter(self.current_drive, 0)

        deleted = writer.delete_test_files()

        messagebox.showinfo("Delete", f"Deleted {deleted} files")

    def update_delete_button(self):

        enabled = False

        if not (self.thread and self.thread.is_alive()):

            selection = self.drive_combo.get()

            if selection:

                drive = self.drive_map[selection]

                test_dir = Path(drive) / "testfiles"

                if test_dir.exists() and list(test_dir.glob("test_*.txt")):
                    enabled = True

        self.delete_btn.config(state="normal" if enabled else "disabled")

        self.root.after(1000, self.update_delete_button)

    def update_log(self):

        while not log_queue.empty():

            msg = log_queue.get()

            if isinstance(msg, dict) and msg.get("type") == "stats":

                speed = msg["speed"] / (1024 * 1024)
                files = msg["files"]
                data = msg["bytes"] / (1024 * 1024)

                self.speed_label.config(text=f"Speed: {speed:.2f} MB/s")
                self.files_label.config(text=f"Files written: {files}")
                self.data_label.config(text=f"Data written: {data:.2f} MB")

            else:

                self.log_box.insert(tk.END, msg)
                self.log_box.yview(tk.END)

        self.root.after(200, self.update_log)


def start_gui():

    root = tk.Tk()
    App(root)
    root.mainloop()