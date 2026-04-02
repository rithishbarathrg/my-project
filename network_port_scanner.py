import socket
import threading
import time
import queue
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

COMMON_PORTS = {
    21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP', 53: 'DNS',
    80: 'HTTP', 110: 'POP3', 143: 'IMAP', 443: 'HTTPS',
    3306: 'MySQL', 3389: 'RDP', 5900: 'VNC', 8080: 'HTTP-Alt'
}

# ---------------------------
# Scanner
# ---------------------------
class PortScanner:
    def __init__(self, target, start_port, end_port, timeout=0.5, max_workers=500):
        self.target = target
        self.start_port = start_port
        self.end_port = end_port
        self.timeout = timeout
        self.max_workers = max_workers
        self._stop_event = threading.Event()

        self.total_ports = max(0, end_port - start_port + 1)
        self.scanned_count = 0
        self.open_ports = []
        self._lock = threading.Lock()
        self.result_queue = queue.Queue()

    def stop(self):
        self._stop_event.set()

    def resolve_target(self):
        return socket.gethostbyname(self.target)

    def _scan_port(self, port):
        if self._stop_event.is_set():
            return
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(self.timeout)
            result = s.connect_ex((self.target, port))

            if result == 0:
                service = COMMON_PORTS.get(port, 'Unknown')

                # 🔥 Banner Grabbing
                banner = ""
                try:
                    s.sendall(b"Hello\r\n")
                    banner = s.recv(1024).decode(errors="ignore").strip()
                except:
                    banner = "No Banner"

                with self._lock:
                    self.open_ports.append((port, service, banner))

                self.result_queue.put(('open', port, service, banner))

            s.close()

        except Exception as e:
            self.result_queue.put(('error', port, str(e)))

        finally:
            with self._lock:
                self.scanned_count += 1
            self.result_queue.put(('progress', self.scanned_count, self.total_ports))

    def run(self):
        sem = threading.Semaphore(self.max_workers)
        threads = []

        for port in range(self.start_port, self.end_port + 1):
            if self._stop_event.is_set():
                break

            sem.acquire()
            t = threading.Thread(target=self._worker_wrapper, args=(sem, port), daemon=True)
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        self.result_queue.put(('done', None, None))

    def _worker_wrapper(self, sem, port):
        try:
            self._scan_port(port)
        finally:
            sem.release()


# ---------------------------
# GUI
# ---------------------------
class ScannerGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Advanced Port Scanner")
        self.geometry("750x550")

        self.scanner = None
        self.scanner_thread = None
        self.start_time = None

        self._build_ui()

    def _build_ui(self):
        frm_top = ttk.LabelFrame(self, text="Scan Settings")
        frm_top.pack(fill="x", padx=10, pady=10)

        ttk.Label(frm_top, text="Target:").grid(row=0, column=0)
        self.ent_target = ttk.Entry(frm_top, width=30)
        self.ent_target.grid(row=0, column=1)

        ttk.Label(frm_top, text="Start Port:").grid(row=0, column=2)
        self.ent_start = ttk.Entry(frm_top, width=10)
        self.ent_start.insert(0, "1")
        self.ent_start.grid(row=0, column=3)

        ttk.Label(frm_top, text="End Port:").grid(row=0, column=4)
        self.ent_end = ttk.Entry(frm_top, width=10)
        self.ent_end.insert(0, "1024")
        self.ent_end.grid(row=0, column=5)

        # Speed Control
        ttk.Label(frm_top, text="Speed:").grid(row=1, column=0)
        self.speed_var = tk.StringVar(value="Normal")
        ttk.Combobox(frm_top, textvariable=self.speed_var,
                     values=["Slow", "Normal", "Fast"], width=10).grid(row=1, column=1)

        ttk.Button(frm_top, text="Quick Scan", command=self.quick_scan).grid(row=1, column=2)

        self.btn_start = ttk.Button(frm_top, text="Start", command=self.start_scan)
        self.btn_start.grid(row=1, column=4)

        self.btn_stop = ttk.Button(frm_top, text="Stop", command=self.stop_scan, state="disabled")
        self.btn_stop.grid(row=1, column=5)

        # Status
        self.var_status = tk.StringVar(value="Idle")
        ttk.Label(self, textvariable=self.var_status).pack()

        self.progress = ttk.Progressbar(self)
        self.progress.pack(fill="x", padx=10, pady=5)

        # Results
        self.txt_results = tk.Text(self, height=20)
        self.txt_results.pack(fill="both", expand=True, padx=10)

        self.txt_results.tag_config("open", foreground="green")
        self.txt_results.tag_config("error", foreground="red")

        # Bottom
        frm_bottom = ttk.Frame(self)
        frm_bottom.pack(fill="x", padx=10, pady=10)

        ttk.Button(frm_bottom, text="Clear", command=self.clear_results).pack(side="left")
        ttk.Button(frm_bottom, text="Save", command=self.save_results).pack(side="right")

    # ------------------
    def append_text(self, text, tag=None):
        self.txt_results.insert(tk.END, text, tag)
        self.txt_results.see(tk.END)

    def quick_scan(self):
        self.ent_start.delete(0, tk.END)
        self.ent_start.insert(0, "1")
        self.ent_end.delete(0, tk.END)
        self.ent_end.insert(0, "1024")

    def start_scan(self):
        target = self.ent_target.get().strip()

        try:
            start_port = int(self.ent_start.get())
            end_port = int(self.ent_end.get())
        except:
            messagebox.showerror("Error", "Invalid ports")
            return

        # Speed Logic
        speed = self.speed_var.get()
        if speed == "Slow":
            timeout, threads = 1, 100
        elif speed == "Fast":
            timeout, threads = 0.2, 1000
        else:
            timeout, threads = 0.5, 500

        self.scanner = PortScanner(target, start_port, end_port, timeout, threads)

        try:
            ip = self.scanner.resolve_target()
            self.append_text(f"Target: {target} ({ip})\n\n")
        except:
            messagebox.showerror("Error", "Invalid target")
            return

        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")

        self.scanner_thread = threading.Thread(target=self.scanner.run, daemon=True)
        self.scanner_thread.start()

        self.after(50, self.poll_results)

    def stop_scan(self):
        if self.scanner:
            self.scanner.stop()

    def clear_results(self):
        self.txt_results.delete("1.0", tk.END)

    def save_results(self):
        if not self.scanner or not self.scanner.open_ports:
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                                 filetypes=[("CSV", "*.csv"), ("Text", "*.txt")])

        if not file_path:
            return

        with open(file_path, "w") as f:
            if file_path.endswith(".csv"):
                f.write("Port,Service,Banner\n")
                for p, s, b in self.scanner.open_ports:
                    f.write(f"{p},{s},{b}\n")
            else:
                for p, s, b in self.scanner.open_ports:
                    f.write(f"{p} {s} {b}\n")

    def poll_results(self):
        try:
            while True:
                msg = self.scanner.result_queue.get_nowait()

                if msg[0] == 'open':
                    _, port, service, banner = msg
                    self.append_text(f"[+] {port} ({service}) → {banner}\n", "open")

                elif msg[0] == 'error':
                    _, port, err = msg
                    self.append_text(f"[!] Error on {port}: {err}\n", "error")

                elif msg[0] == 'progress':
                    _, scanned, total = msg
                    self.progress['maximum'] = total
                    self.progress['value'] = scanned

                elif msg[0] == 'done':
                    self.append_text("\nScan Complete\n")
                    self.btn_start.config(state="normal")
                    self.btn_stop.config(state="disabled")

        except queue.Empty:
            pass

        if self.scanner_thread.is_alive():
            self.after(50, self.poll_results)


# ---------------------------
def main():
    app = ScannerGUI()
    app.mainloop()

if __name__ == "__main__":
    main()