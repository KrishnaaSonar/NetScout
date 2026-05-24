# =============================================================
# services.py - Port to Service Name Mapping
# =============================================================
# This file contains a dictionary that maps well-known port
# numbers to their common service names.
# Example: Port 80 is used by HTTP (web traffic)

# key: value = port number : service name
COMMON_SERVICES = {
    20:   "FTP Data",
    21:   "FTP Control",
    22:   "SSH",
    23:   "Telnet",
    25:   "SMTP",
    53:   "DNS",
    67:   "DHCP Server",
    68:   "DHCP Client",
    69:   "TFTP",
    80:   "HTTP",
    110:  "POP3",
    119:  "NNTP",
    123:  "NTP",
    135:  "MS RPC",
    137:  "NetBIOS Name",
    138:  "NetBIOS Datagram",
    139:  "NetBIOS Session",
    143:  "IMAP",
    161:  "SNMP",
    162:  "SNMP Trap",
    194:  "IRC",
    443:  "HTTPS",
    445:  "SMB",
    465:  "SMTPS",
    514:  "Syslog",
    515:  "LPD/LPR",
    587:  "SMTP (Submission)",
    631:  "IPP (Printing)",
    636:  "LDAPS",
    993:  "IMAPS",
    995:  "POP3S",
    1080: "SOCKS Proxy",
    1194: "OpenVPN",
    1433: "MS SQL Server",
    1521: "Oracle DB",
    1723: "PPTP VPN",
    2049: "NFS",
    2181: "ZooKeeper",
    3306: "MySQL",
    3389: "RDP",
    4444: "Metasploit",
    5432: "PostgreSQL",
    5900: "VNC",
    5985: "WinRM HTTP",
    5986: "WinRM HTTPS",
    6379: "Redis",
    6881: "BitTorrent",
    8080: "HTTP Alternate",
    8443: "HTTPS Alternate",
    8888: "Jupyter Notebook",
    9200: "Elasticsearch",
    27017:"MongoDB",
}


def get_service_name(port: int) -> str:
    """
    Returns the service name for a given port number.
    If the port is not in our dictionary, returns 'Unknown'.

    Args:
        port (int): The port number to look up.

    Returns:
        str: The service name, e.g. 'HTTP', or 'Unknown'.
    """
    return COMMON_SERVICES.get(port, "Unknown")
