# =============================================================
# scanner_core.py - Core Port Scanning Logic
# =============================================================
# This module handles all the actual scanning work:
#   - Resolving domain names to IP addresses
#   - Connecting to ports using Python sockets
#   - Using threads for fast parallel scanning
#   - Saving results to a text file
# =============================================================

import socket                      # For making network connections
import threading                   # For running scans in parallel
from datetime import datetime      # For timestamps in saved files
from services import get_service_name  # Our custom service name lookup


class PortScanner:
    """
    PortScanner handles scanning a range of ports on a target host.

    It uses multithreading so many ports are checked at the same
    time — much faster than checking one by one.
    """

    def __init__(self):
        # List to store results: each item is a dict with port info
        self.open_ports = []

        # Threading lock — prevents two threads from writing to
        # open_ports at the same time (avoids data corruption)
        self.lock = threading.Lock()

        # Flag to allow the user to stop a scan mid-way
        self.stop_requested = False

        # Counters for progress tracking
        self.total_ports = 0
        self.scanned_ports = 0

        # Callback functions set by the GUI
        # These let the core module update the UI without knowing about it
        self.on_progress = None      # Called with (scanned, total)
        self.on_status = None        # Called with a status string
        self.on_port_found = None    # Called when an open port is found
        self.on_complete = None      # Called when scan finishes

    # ----------------------------------------------------------
    # resolve_target()
    # ----------------------------------------------------------
    # Takes a hostname or IP string and converts it to an IP.
    # For example: "google.com" → "142.250.x.x"
    # Returns None if the host cannot be resolved.
    # ----------------------------------------------------------
    def resolve_target(self, target: str):
        try:
            ip = socket.gethostbyname(target.strip())
            return ip
        except socket.gaierror:
            # gaierror = "getaddrinfo error" — name resolution failed
            return None

    # ----------------------------------------------------------
    # scan_port()
    # ----------------------------------------------------------
    # Tries to connect to ONE specific port on the target IP.
    # If connection succeeds → port is open.
    # If connection fails → port is closed or filtered.
    # ----------------------------------------------------------
    def scan_port(self, ip: str, port: int, timeout: float = 0.5):
        """
        Attempts a TCP connection to a single port.

        Args:
            ip (str): Target IP address.
            port (int): Port number to check.
            timeout (float): Seconds to wait before giving up.
        """
        # Check if the user requested a stop before scanning
        if self.stop_requested:
            return

        # Update the live status text in the GUI
        if self.on_status:
            self.on_status(f"Scanning port {port}...")

        try:
            # Create a new TCP socket
            # AF_INET = IPv4, SOCK_STREAM = TCP
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(timeout)  # Don't wait forever

            # connect_ex returns 0 if connection succeeded (port is open)
            result = s.connect_ex((ip, port))
            s.close()

            if result == 0:
                # Port is open! Get the service name for this port
                service = get_service_name(port)

                # Use lock to safely add to shared list
                with self.lock:
                    self.open_ports.append({
                        "port": port,
                        "service": service,
                        "status": "Open"
                    })

                # Notify the GUI that a new open port was found
                if self.on_port_found:
                    self.on_port_found(port, service)

        except Exception:
            # Any error (timeout, refused, etc.) means port is closed
            pass

        finally:
            # Always increment scanned count and update progress
            with self.lock:
                self.scanned_ports += 1
                scanned = self.scanned_ports
                total = self.total_ports

            if self.on_progress:
                self.on_progress(scanned, total)

    # ----------------------------------------------------------
    # start_scan()
    # ----------------------------------------------------------
    # Main scan function. Divides ports into batches and
    # runs them using multiple threads simultaneously.
    # ----------------------------------------------------------
    def start_scan(self, target: str, start_port: int, end_port: int,
                   max_threads: int = 100):
        """
        Starts scanning the given port range on the target.

        Args:
            target (str): IP or domain to scan.
            start_port (int): First port in range.
            end_port (int): Last port in range (inclusive).
            max_threads (int): Max parallel threads (default 100).
        """
        # Reset everything for a fresh scan
        self.open_ports = []
        self.stop_requested = False
        self.scanned_ports = 0
        self.total_ports = (end_port - start_port) + 1

        # Step 1: Resolve the target to an IP address
        ip = self.resolve_target(target)
        if not ip:
            if self.on_status:
                self.on_status(f"ERROR: Could not resolve '{target}'")
            if self.on_complete:
                self.on_complete([], target, start_port, end_port)
            return

        if self.on_status:
            self.on_status(f"Resolved {target} → {ip}. Starting scan...")

        # Step 2: Create threads for all ports in the range
        # We use a semaphore to limit how many run at once
        semaphore = threading.Semaphore(max_threads)
        threads = []

        for port in range(start_port, end_port + 1):
            if self.stop_requested:
                break

            # Each port gets its own thread
            # We wrap scan_port with semaphore to limit concurrency
            t = threading.Thread(
                target=self._thread_worker,
                args=(semaphore, ip, port),
                daemon=True  # Daemon threads die when main program exits
            )
            threads.append(t)
            t.start()

        # Step 3: Wait for all threads to finish
        for t in threads:
            t.join()

        # Step 4: Sort results by port number for clean display
        self.open_ports.sort(key=lambda x: x["port"])

        # Step 5: Save results to file
        self._save_results(target, ip, start_port, end_port)

        # Step 6: Notify GUI that scan is done
        if self.on_status:
            if self.stop_requested:
                self.on_status("Scan stopped by user.")
            else:
                self.on_status(
                    f"Scan complete. {len(self.open_ports)} open port(s) found."
                )

        if self.on_complete:
            self.on_complete(self.open_ports, target, start_port, end_port)

    # ----------------------------------------------------------
    # _thread_worker()
    # ----------------------------------------------------------
    # Helper used by each thread. Acquires semaphore slot,
    # runs scan_port, then releases the slot.
    # ----------------------------------------------------------
    def _thread_worker(self, semaphore, ip: str, port: int):
        """
        Wraps scan_port with a semaphore to limit concurrency.

        Args:
            semaphore: threading.Semaphore to control thread count.
            ip (str): Target IP.
            port (int): Port to scan.
        """
        with semaphore:
            self.scan_port(ip, port)

    # ----------------------------------------------------------
    # stop_scan()
    # ----------------------------------------------------------
    # Sets a flag that tells running threads to stop early.
    # ----------------------------------------------------------
    def stop_scan(self):
        """Requests the scan to stop after current threads finish."""
        self.stop_requested = True

    # ----------------------------------------------------------
    # _save_results()
    # ----------------------------------------------------------
    # Writes scan results to results.txt in the project folder.
    # ----------------------------------------------------------
    def _save_results(self, target: str, ip: str,
                      start_port: int, end_port: int):
        """
        Appends the current scan results to results.txt.

        Args:
            target (str): Original target entered by user.
            ip (str): Resolved IP address.
            start_port (int): Start of scanned range.
            end_port (int): End of scanned range.
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            with open("results.txt", "a") as f:
                f.write("=" * 50 + "\n")
                f.write(f"Scan Date : {timestamp}\n")
                f.write(f"Target    : {target} ({ip})\n")
                f.write(f"Port Range: {start_port} - {end_port}\n")
                f.write(f"Open Ports: {len(self.open_ports)}\n")
                f.write("-" * 50 + "\n")

                if self.open_ports:
                    for entry in self.open_ports:
                        f.write(
                            f"  Port {entry['port']:>5}  |  "
                            f"{entry['service']:<20}  |  {entry['status']}\n"
                        )
                else:
                    f.write("  No open ports found.\n")

                f.write("=" * 50 + "\n\n")

        except Exception as e:
            print(f"[Warning] Could not save results: {e}")
