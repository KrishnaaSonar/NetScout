# NetScout - Port Scanner

A beginner-friendly cybersecurity tool built with Python.
Scan any IP address or domain for open ports with a modern dark-themed GUI.
Built as a learning project for understanding network ports, sockets, and multithreading.

---

## Features

- Scan any IP address or domain name
- Define a custom port range
- Detects open ports using TCP socket connections
- Maps common ports to service names (SSH, HTTP, MySQL, RDP, etc.)
- Multithreaded scanning — up to 100 ports checked in parallel
- Live results displayed in real time
- Progress bar and live status updates
- Scan history panel during runtime
- Auto-saves results to `results.txt`

---

## Project Structure

```
NetScout/
├── scanner.py        ← Main file — run this to launch the app
├── scanner_core.py   ← Scanning engine (sockets + threading)
├── services.py       ← Port to service name dictionary
├── results.txt       ← Auto-generated on first scan
└── README.md
```

---

## Requirements

- Python 3.8 or higher
- CustomTkinter

Install the dependency:

```bash
pip install customtkinter
```

---

## How to Run

```bash
git clone https://github.com/your-username/port-scanner-v5.git
cd port-scanner-v5
pip install customtkinter
python scanner.py
```

---

## Usage

1. Enter a **Target** — an IP address like `192.168.1.1` or a domain like `scanme.nmap.org`
2. Enter a **Start Port** and **End Port** (e.g. 1 to 1024)
3. Click **START SCAN**
4. Open ports appear live in the results area with their service name
5. Results are automatically saved to `results.txt`
6. Click **STOP** at any time to cancel the scan

---

## Safe Testing Targets

```
scanme.nmap.org
```

This is a public server maintained by the Nmap project specifically for testing port scanners. It is safe and legal to scan.
```
127.0.0.1 or localhost
```

This will scan your own machine.

---

## How It Works

### services.py
Contains a dictionary mapping 50+ port numbers to their service names.
Example: `{22: "SSH", 80: "HTTP", 3306: "MySQL"}`.
The `get_service_name(port)` function looks up any port and returns its name or "Unknown".

### scanner_core.py
The core scanning engine, completely independent of the GUI.

- `resolve_target()` — Converts a domain name to an IP using `socket.gethostbyname()`
- `scan_port()` — Opens a TCP socket to one port. If `connect_ex()` returns 0, the port is open
- `start_scan()` — Loops through the port range, spawning a thread per port with a `threading.Semaphore` to cap concurrency at 100 threads
- `threading.Lock` — Protects shared data (`open_ports` list) from race conditions
- Callback functions (`on_status`, `on_progress`, `on_port_found`, `on_complete`) update the GUI without the core knowing anything about it
- `_save_results()` — Appends a formatted scan report to `results.txt`

### scanner.py
The GUI built with CustomTkinter.

- Dark theme using a GitHub-style color palette
- Input fields for target, start port, and end port
- Start, Stop, and Save buttons
- Real-time results textbox with auto-scroll
- Progress bar tied to scan completion percentage
- Right-side history panel showing all scans run in the session
- Uses `threading.Thread` to run the scan in the background and `self.after()` to safely update the GUI from that thread

---

## What You Learn From This Project

| Concept | Location |
|---|---|
| TCP socket connections | `scanner_core.py` → `scan_port()` |
| DNS resolution | `scanner_core.py` → `resolve_target()` |
| Multithreading | `scanner_core.py` → `start_scan()` |
| Thread safety with locks | `scanner_core.py` → `self.lock` |
| Semaphore for concurrency limiting | `scanner_core.py` → `threading.Semaphore` |
| Callback / event pattern | `scanner_core.py` + `scanner.py` |
| GUI development with CustomTkinter | `scanner.py` |
| File I/O | `scanner_core.py` → `_save_results()` |

---

## Sample Output (results.txt)

```
==================================================
Scan Date : 2025-01-15 14:32:10
Target    : scanme.nmap.org (45.33.32.156)
Port Range: 1 - 1024
Open Ports: 3
--------------------------------------------------
  Port    22  |  SSH                  |  Open
  Port    80  |  HTTP                 |  Open
  Port   443  |  HTTPS                |  Open
==================================================
```

---

## Disclaimer

This tool is intended for **educational purposes only**. Only scan systems and networks that you own or have explicit permission to test.
Unauthorized port scanning may be illegal in your jurisdiction.

---

## Tech Stack

- **Language** — Python 3
- **GUI** — CustomTkinter
- **Networking** — socket (stdlib)
- **Concurrency** — threading (stdlib)
- **File Handling** — open / write (stdlib)

---

## Author

Krishna Sonar
