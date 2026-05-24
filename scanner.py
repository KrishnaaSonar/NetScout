
import threading                          
import customtkinter as ctk             
from tkinter import messagebox            
from datetime import datetime             
from scanner_core import PortScanner      


# App Configuration
ctk.set_appearance_mode("dark")           # Dark theme
ctk.set_default_color_theme("blue")       # Blue accent color


# This class builds the entire GUI window and handles all user interactions like clicking Scan, Stop, Save, etc.

class PortScannerApp(ctk.CTk):
    def __init__(self):
        super().__init__()  # Initialize the parent CTk window

        self.title("Port Scanner")
        self.configure(fg_color="#0d1117") 
        self.scanner = PortScanner()

        # Scan history stored in memory during runtime
        # Each entry is a dict: {target, range, open_count, timestamp}
        self.scan_history = []

        # Flag: is a scan currently running?
        self.scan_running = False

        # Build the UI
        self._build_ui()

        # Connect scanner callbacks to GUI update methods
        self._connect_callbacks()


    # Creates all the visual components of the window. Organized into sections: Header, Left Panel, Right Panel.
    def _build_ui(self):

        header = ctk.CTkFrame(self, fg_color="#161b22", corner_radius=0,
                               height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="NetScout",
            font=ctk.CTkFont(family="Times New Roman", size=30, weight="bold"),
            text_color="#58a6ff"
        ).pack(side="left", padx=20, pady=12)

        ctk.CTkLabel(
            header,
            text="Port Scanner | Network Recon",
            font=ctk.CTkFont(size=13),
            text_color="#484f58"
        ).pack(side="right", padx=20)

        # ── MAIN BODY (Left + Right Panels) ───────────────────
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=16, pady=12)

        # Left panel: inputs + status + results
        left = ctk.CTkFrame(body, fg_color="#161b22", corner_radius=12)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))

        # Right panel: scan history
        right = ctk.CTkFrame(body, fg_color="#161b22", corner_radius=12,
                              width=230)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)

        self._build_left_panel(left)
        self._build_right_panel(right)

    # _build_left_panel()
    # Creates input fields, scan controls, progress, results
    def _build_left_panel(self, parent):

        ctk.CTkLabel(
            parent, text="TARGET CONFIGURATION",
            font=ctk.CTkFont(family="Courier New", size=13, weight="bold"),
            text_color="#484f58"
        ).pack(anchor="w", padx=16, pady=(14, 2))

        # ── Input Frame ───────────────────────────────────────
        inp = ctk.CTkFrame(parent, fg_color="#0d1117", corner_radius=8)
        inp.pack(fill="x", padx=12, pady=(0, 10))

        # Row 1: Target IP / Domain
        row1 = ctk.CTkFrame(inp, fg_color="transparent")
        row1.pack(fill="x", padx=10, pady=(10, 4))

        ctk.CTkLabel(
            row1, text="Target IP / Domain",
            font=ctk.CTkFont(size=12),
            text_color="#8b949e", width=140, anchor="w"
        ).pack(side="left")

        self.entry_target = ctk.CTkEntry(
            row1, placeholder_text="e.g. 192.168.1.1 or scanme.nmap.org",
            font=ctk.CTkFont(family="Courier New", size=12),
            fg_color="#161b22", border_color="#30363d",
            text_color="#e6edf3", height=34
        )
        self.entry_target.pack(side="left", fill="x", expand=True)

        # Row 2: Port Range
        row2 = ctk.CTkFrame(inp, fg_color="transparent")
        row2.pack(fill="x", padx=10, pady=(4, 10))

        ctk.CTkLabel(
            row2, text="Port Range",
            font=ctk.CTkFont(size=12),
            text_color="#8b949e", width=140, anchor="w"
        ).pack(side="left")

        self.entry_start = ctk.CTkEntry(
            row2, placeholder_text="Start (1)",
            font=ctk.CTkFont(family="Courier New", size=12),
            fg_color="#161b22", border_color="#30363d",
            text_color="#e6edf3", height=34, width=100
        )
        self.entry_start.pack(side="left", padx=(0, 6))

        ctk.CTkLabel(
            row2, text="→",
            text_color="#484f58", font=ctk.CTkFont(size=14)
        ).pack(side="left", padx=4)

        self.entry_end = ctk.CTkEntry(
            row2, placeholder_text="End (1024)",
            font=ctk.CTkFont(family="Courier New", size=12),
            fg_color="#161b22", border_color="#30363d",
            text_color="#e6edf3", height=34, width=100
        )
        self.entry_end.pack(side="left")

        # ── Control Buttons ───────────────────────────────────
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(fill="x", padx=12, pady=(0, 8))

        self.btn_scan = ctk.CTkButton(
            btn_frame,
            text="▶  START SCAN",
            font=ctk.CTkFont(family="Courier New", size=13, weight="bold"),
            fg_color="#238636", hover_color="#2ea043",
            text_color="#ffffff", height=40, corner_radius=8,
            command=self._on_scan_click
        )
        self.btn_scan.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.btn_stop = ctk.CTkButton(
            btn_frame,
            text="■  STOP",
            font=ctk.CTkFont(family="Courier New", size=13, weight="bold"),
            fg_color="#b62324", hover_color="#da3633",
            text_color="#ffffff", height=40, corner_radius=8,
            state="disabled",
            command=self._on_stop_click
        )
        self.btn_stop.pack(side="left", padx=(0, 6))

        self.btn_save = ctk.CTkButton(
            btn_frame,
            text="💾  SAVE",
            font=ctk.CTkFont(size=12),
            fg_color="#1f6feb", hover_color="#388bfd",
            text_color="#ffffff", height=40, corner_radius=8,
            command=self._on_save_click
        )
        self.btn_save.pack(side="left")

        # ── Progress Bar ──────────────────────────────────────
        prog_frame = ctk.CTkFrame(parent, fg_color="transparent")
        prog_frame.pack(fill="x", padx=12, pady=(0, 4))

        self.progress_bar = ctk.CTkProgressBar(
            prog_frame,
            fg_color="#21262d", progress_color="#58a6ff",
            height=8, corner_radius=4
        )
        self.progress_bar.pack(fill="x")
        self.progress_bar.set(0)

        # ── Status Label ──────────────────────────────────────
        self.lbl_status = ctk.CTkLabel(
            parent,
            text="Ready. Enter target and port range to begin.",
            font=ctk.CTkFont(family="Courier New", size=12),
            text_color="#58a6ff", anchor="w"
        )
        self.lbl_status.pack(fill="x", padx=16, pady=(2, 8))

        # ── Results Area ──────────────────────────────────────
        ctk.CTkLabel(
            parent, text="SCAN RESULTS",
            font=ctk.CTkFont(family="Courier New", size=13, weight="bold"),
            text_color="#484f58"
        ).pack(anchor="w", padx=16, pady=(4, 2))

        # Results displayed as monospaced text in a scrollable box
        self.results_box = ctk.CTkTextbox(
            parent,
            font=ctk.CTkFont(family="Courier New", size=13),
            fg_color="#0d1117",
            text_color="#e6edf3",
            border_color="#21262d",
            border_width=1,
            corner_radius=8,
            wrap="none"
        )
        self.results_box.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.results_box.configure(state="disabled")

        # Initial placeholder text in results area
        self._results_write(
            "  NetScout Port Scanner is Ready\n"
            "  ─────────────────────────────────────────\n"
            "  Enter a target and port range, then click\n"
            "  START SCAN to begin reconnaissance.\n\n"
            "  Tip: Try scanme.nmap.org for safe testing!\n"
        )

    # _build_right_panel()
    # Creates the scan history panel on the right side
    def _build_right_panel(self, parent):

        ctk.CTkLabel(
            parent, text="SCAN HISTORY",
            font=ctk.CTkFont(family="Courier New", size=13, weight="bold"),
            text_color="#484f58"
        ).pack(anchor="w", padx=14, pady=(14, 6))

        # Scrollable frame to hold history cards
        self.history_scroll = ctk.CTkScrollableFrame(
            parent,
            fg_color="transparent",
            scrollbar_button_color="#21262d",
            scrollbar_button_hover_color="#30363d"
        )
        self.history_scroll.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Placeholder shown when no history yet
        self.lbl_no_history = ctk.CTkLabel(
            self.history_scroll,
            text="No scans yet.\nRun a scan to\nsee history here.",
            font=ctk.CTkFont(size=11),
            text_color="#484f58",
            justify="center"
        )
        self.lbl_no_history.pack(pady=40)

    # _connect_callbacks()
    # Links scanner events to GUI update methods
    def _connect_callbacks(self):
        self.scanner.on_status = self._cb_status
        self.scanner.on_progress = self._cb_progress
        self.scanner.on_port_found = self._cb_port_found
        self.scanner.on_complete = self._cb_complete

    # Event Handlers (Button clicks)

    def _on_scan_click(self):
        """Called when user clicks START SCAN."""

        # Read and validate inputs
        target = self.entry_target.get().strip()
        start_str = self.entry_start.get().strip()
        end_str = self.entry_end.get().strip()

        # Use defaults if fields are empty
        start_str = start_str if start_str else "1"
        end_str = end_str if end_str else "1024"

        # Validate target
        if not target:
            messagebox.showerror("Input Error", "Please enter a target IP or domain.")
            return

        # Validate port numbers are integers
        try:
            start_port = int(start_str)
            end_port = int(end_str)
        except ValueError:
            messagebox.showerror("Input Error", "Port numbers must be integers.")
            return

        # Validate port range
        if start_port < 1 or end_port > 65535 or start_port > end_port:
            messagebox.showerror(
                "Input Error",
                "Ports must be 1–65535 and Start must be ≤ End."
            )
            return

        # Clear results area for new scan
        self._results_clear()
        self._results_write(
            f"  Target    : {target}\n"
            f"  Port Range: {start_port} – {end_port}\n"
            f"  Total Ports: {end_port - start_port + 1}\n"
            f"  ─────────────────────────────────────────\n\n"
        )

        # Reset progress bar
        self.progress_bar.set(0)

        # Update button states
        self.btn_scan.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.scan_running = True

        # Run the scan in a background thread so the GUI stays responsive
        scan_thread = threading.Thread(
            target=self.scanner.start_scan,
            args=(target, start_port, end_port),
            daemon=True
        )
        scan_thread.start()

    def _on_stop_click(self):
        """Called when user clicks STOP."""
        self.scanner.stop_scan()
        self.lbl_status.configure(text="Stopping scan...")

    def _on_save_click(self):
        """Called when user clicks SAVE. Results auto-save during scan,
        but this gives user visual confirmation."""
        messagebox.showinfo(
            "Saved",
            "Scan results are automatically saved to:\n results.txt"
        )

    # Scanner Callbacks (called from background thread)
    # These use self.after() to safely update the GUI from
    # a non-main thread.

    def _cb_status(self, message: str):
        """Updates the status label text."""
        # self.after schedules GUI update on the main thread
        self.after(0, lambda: self.lbl_status.configure(text=message))

    def _cb_progress(self, scanned: int, total: int):
        """Updates the progress bar."""
        progress = scanned / total if total > 0 else 0
        self.after(0, lambda: self.progress_bar.set(progress))

    def _cb_port_found(self, port: int, service: str):
        """Appends a found open port to the results box."""
        line = f"  [OPEN]  Port {port:<6}  │  {service}\n"
        self.after(0, lambda: self._results_append(line, tag="open"))

    def _cb_complete(self, open_ports, target, start_port, end_port):
        """Called when the scan finishes. Updates history panel."""

        # Build summary line
        count = len(open_ports)
        summary = (
            f"\n  ─────────────────────────────────────────\n"
            f"  Scan complete.\n"
            f"  Found {count} open port(s).\n"
        )
        self.after(0, lambda: self._results_append(summary))

        # Reset button states
        self.after(0, lambda: self.btn_scan.configure(state="normal"))
        self.after(0, lambda: self.btn_stop.configure(state="disabled"))
        self.scan_running = False

        # Set progress to 100%
        self.after(0, lambda: self.progress_bar.set(1.0))

        # Add to history panel
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = {
            "target": target,
            "start": start_port,
            "end": end_port,
            "count": count,
            "time": timestamp
        }
        self.scan_history.append(entry)
        self.after(0, lambda: self._add_history_card(entry))

    # Helper: Results Textbox Methods

    def _results_write(self, text: str):
        """Clears and writes text to the results box."""
        self.results_box.configure(state="normal")
        self.results_box.delete("1.0", "end")
        self.results_box.insert("end", text)
        self.results_box.configure(state="disabled")

    def _results_clear(self):
        """Clears all text in the results box."""
        self.results_box.configure(state="normal")
        self.results_box.delete("1.0", "end")
        self.results_box.configure(state="disabled")

    def _results_append(self, text: str, tag: str = ""):
        """Appends text to the results box."""
        self.results_box.configure(state="normal")
        self.results_box.insert("end", text)
        self.results_box.see("end")  # Auto-scroll to bottom
        self.results_box.configure(state="disabled")

    # Helper: Scan History Card
    def _add_history_card(self, entry: dict):
        """Adds a new scan entry card to the history panel."""

        # Remove placeholder label on first history entry
        if len(self.scan_history) == 1:
            self.lbl_no_history.destroy()

        # Create a card frame for this history entry
        card = ctk.CTkFrame(
            self.history_scroll,
            fg_color="#0d1117",
            corner_radius=8,
            border_color="#21262d",
            border_width=1
        )
        card.pack(fill="x", pady=(0, 6))

        # Target label
        ctk.CTkLabel(
            card,
            text=f"⬡ {entry['target']}",
            font=ctk.CTkFont(family="Courier New", size=11, weight="bold"),
            text_color="#58a6ff",
            anchor="w"
        ).pack(fill="x", padx=10, pady=(8, 0))

        # Port range
        ctk.CTkLabel(
            card,
            text=f"Ports: {entry['start']} – {entry['end']}",
            font=ctk.CTkFont(size=10),
            text_color="#8b949e",
            anchor="w"
        ).pack(fill="x", padx=10)

        # Open ports count with color coding
        count_color = "#3fb950" if entry['count'] > 0 else "#6e7681"
        ctk.CTkLabel(
            card,
            text=f"Open: {entry['count']} port(s)",
            font=ctk.CTkFont(family="Courier New", size=11, weight="bold"),
            text_color=count_color,
            anchor="w"
        ).pack(fill="x", padx=10)

        # Timestamp
        ctk.CTkLabel(
            card,
            text=f"@ {entry['time']}",
            font=ctk.CTkFont(size=9),
            text_color="#484f58",
            anchor="w"
        ).pack(fill="x", padx=10, pady=(0, 8))


# Entry Point
# This block runs only when you execute scanner.py directly.
# It creates the app window and starts the event loop.

if __name__ == "__main__":
    app = PortScannerApp()
    app.mainloop()
