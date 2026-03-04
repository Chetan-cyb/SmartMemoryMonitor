import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import csv, os, getpass
from datetime import datetime
import psutil

from memory_monitor import get_ram_info
from process_monitor import (
    get_running_processes,
    update_memory_history,
    memory_history
)
from leak_detector import detect_memory_leak

REFRESH_TIME = 10000
REPORT_FILE = "memory_leak_report.csv"


class MemoryLeakGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Memory Leak Detection System")
        self.root.geometry("1350x750")

        self.current_user = getpass.getuser()
        self.selected_pid = None
        self.notified_pids = set()

        # System RAM history
        self.used_ram_history = []
        self.free_ram_history = []
        self.MAX_POINTS = 10

        self.ram_label = tk.Label(root, font=("Arial", 11, "bold"))
        self.ram_label.pack(pady=5)

        main_frame = tk.Frame(root)
        main_frame.pack(fill="both", expand=True)

        # TABLE
        table_frame = tk.Frame(main_frame)
        table_frame.pack(side="left", fill="both", expand=True)

        self.tree = ttk.Treeview(
            table_frame,
            columns=("PID", "Process", "Type", "Memory", "Status"),
            show="headings"
        )

        for col, w in zip(
            ("PID", "Process", "Type", "Memory", "Status"),
            (80, 220, 140, 120, 150)
        ):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w)

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select_process)

        graph_frame = tk.Frame(main_frame)
        graph_frame.pack(side="right", fill="both", expand=True)

        self.sys_fig, self.sys_ax = plt.subplots(figsize=(5, 3))
        self.sys_canvas = FigureCanvasTkAgg(self.sys_fig, master=graph_frame)
        self.sys_canvas.get_tk_widget().pack(fill="both", expand=True)

        self.proc_fig, self.proc_ax = plt.subplots(figsize=(5, 3))
        self.proc_canvas = FigureCanvasTkAgg(self.proc_fig, master=graph_frame)
        self.proc_canvas.get_tk_widget().pack(fill="both", expand=True)

        self.init_report()
        self.update_ui()

    # REPORT
    def init_report(self):
        if not os.path.exists(REPORT_FILE):
            with open(REPORT_FILE, "w", newline="") as f:
                csv.writer(f).writerow(
                    ["Time", "PID", "Process", "Type", "Memory_MB", "Status"]
                )

    def write_report(self, pid, name, ptype, mem, status):
        with open(REPORT_FILE, "a", newline="") as f:
            csv.writer(f).writerow(
                [datetime.now(), pid, name, ptype, f"{mem:.2f}", status]
            )

    # MAIN LOOP
    def update_ui(self):
        ram = get_ram_info("MB")
        self.ram_label.config(
            text=f"Total: {ram['total_ram']:.2f} MB | "
                 f"Used: {ram['used_ram']:.2f} MB | "
                 f"Available: {ram['available_ram']:.2f} MB"
        )

        self.used_ram_history.append(ram["used_ram"])
        self.free_ram_history.append(ram["available_ram"])
        if len(self.used_ram_history) > self.MAX_POINTS:
            self.used_ram_history.pop(0)
            self.free_ram_history.pop(0)
        self.update_system_graph()

        for row in self.tree.get_children():
            self.tree.delete(row)

        processes = get_running_processes()
        update_memory_history(processes)

        user_apps = []
        background_apps = []

        for p in processes:
            pid, name = p["pid"], p["name"]
            mem_mb = p["memory"] / (1024 ** 2)
            history = memory_history.get(pid, [])
            status = detect_memory_leak(history)

            try:
                username = psutil.Process(pid).username()
                ptype = "User App" if self.current_user in username else "Background"
            except:
                ptype = "Background"

            row = (pid, name, ptype, mem_mb, status)

            if ptype == "User App":
                user_apps.append(row)
            else:
                background_apps.append(row)

            if status == "POSSIBLE_LEAK":
                self.write_report(pid, name, ptype, mem_mb, status)
                if pid not in self.notified_pids:
                    messagebox.showwarning(
                        "Memory Leak Detected",
                        f"{name} (PID {pid})\nMemory: {mem_mb:.2f} MB"
                    )
                    self.notified_pids.add(pid)

        # Sort each category
        user_apps.sort(key=lambda x: x[3], reverse=True)
        background_apps.sort(key=lambda x: x[3], reverse=True)

        for p in user_apps + background_apps:
            self.tree.insert(
                "", "end",
                values=(p[0], p[1], p[2], f"{p[3]:.2f}", p[4])
            )

        if self.selected_pid:
            self.update_process_graph(self.selected_pid)

        self.root.after(REFRESH_TIME, self.update_ui)

    # GRAPHS
    def update_system_graph(self):
        self.sys_ax.clear()
        self.sys_ax.set_title("System Memory Usage")
        self.sys_ax.plot(self.used_ram_history, label="Used")
        self.sys_ax.plot(self.free_ram_history, label="Available")
        self.sys_ax.legend()
        self.sys_canvas.draw()

    def on_select_process(self, event):
        sel = self.tree.selection()
        if sel:
            self.selected_pid = int(self.tree.item(sel[0])["values"][0])
            self.update_process_graph(self.selected_pid)

    def update_process_graph(self, pid):
        self.proc_ax.clear()
        self.proc_ax.set_title(f"Memory Trend PID {pid}")
        hist = memory_history.get(pid, [])
        self.proc_ax.plot([m / (1024 ** 2) for m in hist], marker="o")
        self.proc_canvas.draw()


if __name__ == "__main__":
    root = tk.Tk()
    MemoryLeakGUI(root)
    root.mainloop()
