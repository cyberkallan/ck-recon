#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║   ██████╗██╗  ██╗     ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗      ║
║  ██╔════╝██║ ██╔╝     ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║     ║
║  ██║     █████╔╝█████╗██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║     ║
║  ██║     ██╔═██╗╚════╝██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║     ║
║  ╚██████╗██║  ██╗     ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║     ║
║   ╚═════╝╚═╝  ╚═╝     ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝╚═╝  ╚═══╝    ║
║                                                                          ║
║   CK-RECON v3.0 ULTRA — Advanced OSINT Reconnaissance Framework         ║
║   Author : CyberKallan (Arjun T M)                                      ║
║   GitHub : github.com/cyberkallan                                        ║
║   Web    : arjunarz.in                                                   ║
║   Award  : Best Arctic Coder in Cybersecurity 2023 — India Book Record   ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝

Advanced OSINT reconnaissance framework with 20+ scanning modules,
interactive terminal UI, web dashboard, and cross-platform support.

Works on: Termux | Kali Linux | Parrot OS | Windows | macOS

Usage:
    python ck_recon.py                          # Interactive menu
    python ck_recon.py -t example.com           # Quick scan
    python ck_recon.py -t example.com --full    # Full scan (all modules)
    python ck_recon.py --web                    # Launch web dashboard
    python ck_recon.py -h                       # Help

License: GNU General Public License v3.0
"""

__version__ = "3.0.0"
__author__ = "CyberKallan (Arjun T M)"
__github__ = "https://github.com/cyberkallan"
__website__ = "https://arjunarz.in"
__instagram__ = "https://instagram.com/imarjunarz"
__youtube__ = "https://youtube.com/@cyberkallan2"

# ═══════════════════════════════════════════════════════════════
#  SECTION 1: IMPORTS
# ═══════════════════════════════════════════════════════════════

import argparse
import concurrent.futures
import io
import json
import os
import platform
import re
import socket
import ssl
import struct
import subprocess
import sys
import textwrap
import threading
import time
import traceback
import urllib.parse
import urllib.request

# Fix Windows encoding issues
if os.name == 'nt':
    os.system('')  # Enable ANSI escape codes on Windows
    if hasattr(sys, 'stdout') and hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    os.environ.setdefault('PYTHONIOENCODING', 'utf-8')

from collections import defaultdict, OrderedDict
from datetime import datetime
from pathlib import Path

# Check and import dependencies
MISSING_DEPS = []

try:
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
except ImportError:
    MISSING_DEPS.append("requests")

try:
    import dns.resolver
    import dns.reversename
    import dns.exception
except ImportError:
    MISSING_DEPS.append("dnspython")

try:
    import whois as python_whois
except ImportError:
    MISSING_DEPS.append("python-whois")

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn, TaskProgressColumn
    from rich.prompt import Prompt, IntPrompt, Confirm
    from rich.tree import Tree
    from rich.text import Text
    from rich.columns import Columns
    from rich.live import Live
    from rich.align import Align
    from rich import box
    from rich.rule import Rule
    from rich.style import Style
except ImportError:
    MISSING_DEPS.append("rich")

if MISSING_DEPS:
    print(f"\n[!] Missing dependencies: {', '.join(MISSING_DEPS)}")
    print(f"[*] Install them with: pip install {' '.join(MISSING_DEPS)}")
    print(f"[*] Or run: pip install -r requirements.txt\n")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════
#  SECTION 2: CONSTANTS & CONFIGURATION
# ═══════════════════════════════════════════════════════════════

# Force Rich to use UTF-8
os.environ['PYTHONIOENCODING'] = 'utf-8'

console = Console(force_terminal=True)

TOOL_NAME = "CK-RECON"
TOOL_VERSION = __version__
TOOL_CODENAME = "ULTRA"

# Color scheme
C_CYAN = "bright_cyan"
C_GREEN = "bright_green"
C_RED = "bright_red"
C_YELLOW = "bright_yellow"
C_PURPLE = "purple"
C_BLUE = "bright_blue"
C_WHITE = "bright_white"
C_DIM = "dim"
C_BOLD = "bold"

# Default configuration
DEFAULT_CONFIG = {
    "threads": 100,
    "timeout": 5,
    "port_range": "top100",
    "stealth_delay": 0.5,
    "max_subdomains_bruteforce": 5000,
    "max_directory_bruteforce": 500,
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "follow_redirects": True,
    "proxy": None,
    "output_dir": "reports",
    "stealth_mode": False,
}

# Top 100 common ports
TOP_100_PORTS = [
    21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993, 995,
    1723, 3306, 3389, 5900, 8080, 8443, 8888, 20, 69, 161, 162, 389, 636,
    1433, 1521, 2049, 2082, 2083, 2086, 2087, 3000, 3001, 5000, 5001, 5432,
    5984, 6379, 6667, 8000, 8008, 8081, 8082, 8083, 8084, 8085, 8086, 8087,
    8088, 8089, 8090, 8181, 8443, 8880, 8888, 9000, 9090, 9200, 9300, 9418,
    9999, 10000, 27017, 27018, 28017, 49152, 49153, 49154, 49155, 49156,
    465, 587, 990, 992, 994, 1025, 1080, 1194, 1241, 1311, 1434, 1900, 2000,
    2222, 4000, 4443, 4444, 4567, 4848, 5555, 5800, 6000, 7000, 7001, 7443,
    8009, 8180,
]

# Common service banners
PORT_SERVICES = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 111: "RPCbind", 135: "MSRPC", 139: "NetBIOS",
    143: "IMAP", 443: "HTTPS", 445: "SMB", 465: "SMTPS", 587: "SMTP/TLS",
    993: "IMAPS", 995: "POP3S", 1433: "MSSQL", 1521: "Oracle",
    1723: "PPTP", 2049: "NFS", 3306: "MySQL", 3389: "RDP",
    5432: "PostgreSQL", 5900: "VNC", 6379: "Redis", 8080: "HTTP-Alt",
    8443: "HTTPS-Alt", 9090: "WebUI", 9200: "Elasticsearch",
    27017: "MongoDB", 6667: "IRC",
}

# WAF signatures
WAF_SIGNATURES = {
    "Cloudflare": ["cf-ray", "cloudflare", "__cfduid", "cf-cache-status"],
    "AWS WAF": ["x-amzn-requestid", "x-amz-cf-id", "awselb"],
    "Akamai": ["akamai", "x-akamai-transformed", "akamaighost"],
    "Sucuri": ["sucuri", "x-sucuri-id", "x-sucuri-cache"],
    "Imperva/Incapsula": ["incap_ses", "visid_incap", "x-iinfo", "x-cdn"],
    "F5 BIG-IP": ["bigipserver", "f5", "x-wa-info"],
    "Barracuda": ["barra_counter_session", "barracuda"],
    "ModSecurity": ["mod_security", "modsecurity", "nyob"],
    "Wordfence": ["wordfence", "wfvt_"],
    "DDoS-Guard": ["ddos-guard"],
    "Fastly": ["fastly", "x-fastly-request-id"],
    "StackPath": ["stackpath", "x-sp-"],
}

# Technology signatures
TECH_SIGNATURES = {
    "WordPress": {"paths": ["/wp-login.php", "/wp-admin/", "/wp-content/"], "headers": [], "body": ["wp-content", "wp-includes", "wordpress"]},
    "Joomla": {"paths": ["/administrator/"], "headers": [], "body": ["joomla", "/media/system/js/"]},
    "Drupal": {"paths": ["/user/login"], "headers": ["x-drupal-cache", "x-generator"], "body": ["drupal", "sites/default/files"]},
    "React": {"paths": [], "headers": [], "body": ["react", "_reactRootContainer", "react-root"]},
    "Angular": {"paths": [], "headers": [], "body": ["ng-version", "ng-app", "angular"]},
    "Vue.js": {"paths": [], "headers": [], "body": ["vue.js", "v-cloak", "__vue__"]},
    "Next.js": {"paths": ["/_next/"], "headers": ["x-nextjs-cache"], "body": ["__next", "_next/static"]},
    "Laravel": {"paths": [], "headers": ["set-cookie"], "body": ["laravel_session", "csrf-token"]},
    "Django": {"paths": ["/admin/"], "headers": [], "body": ["csrfmiddlewaretoken", "django"]},
    "Express.js": {"paths": [], "headers": ["x-powered-by"], "body": []},
    "Nginx": {"paths": [], "headers": ["server"], "body": []},
    "Apache": {"paths": [], "headers": ["server"], "body": []},
    "IIS": {"paths": [], "headers": ["server", "x-powered-by"], "body": []},
    "PHP": {"paths": [], "headers": ["x-powered-by"], "body": []},
    "ASP.NET": {"paths": [], "headers": ["x-aspnet-version", "x-powered-by"], "body": ["__viewstate", "__eventvalidation"]},
    "jQuery": {"paths": [], "headers": [], "body": ["jquery", "jquery.min.js"]},
    "Bootstrap": {"paths": [], "headers": [], "body": ["bootstrap", "bootstrap.min.css"]},
    "Cloudflare": {"paths": [], "headers": ["cf-ray", "server"], "body": []},
    "Google Analytics": {"paths": [], "headers": [], "body": ["google-analytics.com", "gtag", "ga.js"]},
    "reCAPTCHA": {"paths": [], "headers": [], "body": ["recaptcha", "g-recaptcha"]},
}

# Security headers to check
SECURITY_HEADERS = [
    ("Strict-Transport-Security", "HSTS", "Forces HTTPS connections"),
    ("Content-Security-Policy", "CSP", "Prevents XSS and injection attacks"),
    ("X-Content-Type-Options", "XCTO", "Prevents MIME type sniffing"),
    ("X-Frame-Options", "XFO", "Prevents clickjacking attacks"),
    ("Referrer-Policy", "RP", "Controls referrer information"),
    ("Permissions-Policy", "PP", "Controls browser feature permissions"),
    ("X-XSS-Protection", "XXSS", "Legacy XSS protection"),
    ("Cross-Origin-Opener-Policy", "COOP", "Isolates browsing context"),
    ("Cross-Origin-Resource-Policy", "CORP", "Controls cross-origin reads"),
    ("Cross-Origin-Embedder-Policy", "COEP", "Controls cross-origin embedding"),
]

# Common directories to scan
COMMON_DIRS = [
    "admin", "administrator", "login", "wp-admin", "wp-login.php",
    "dashboard", "cpanel", "phpmyadmin", "api", "api/v1", "api/v2",
    "graphql", "swagger", "docs", "doc", "documentation",
    ".git", ".env", ".htaccess", ".svn", "backup", "backups",
    "config", "configuration", "setup", "install", "test", "tests",
    "debug", "console", "shell", "cmd", "terminal", "server-status",
    "server-info", "info.php", "phpinfo.php", "status", "health",
    "robots.txt", "sitemap.xml", "crossdomain.xml", "security.txt",
    ".well-known", "uploads", "upload", "files", "media", "images",
    "assets", "static", "public", "private", "secret", "hidden",
    "database", "db", "sql", "dump", "export", "log", "logs",
    "temp", "tmp", "cache", "old", "new", "dev", "staging", "prod",
    "panel", "portal", "manage", "manager", "control", "user", "users",
    "account", "accounts", "register", "signup", "signin", "auth",
    "oauth", "token", "key", "keys", "cgi-bin", "bin", "scripts",
    "includes", "vendor", "node_modules", "wp-content", "wp-includes",
]


# ═══════════════════════════════════════════════════════════════
#  SECTION 3: BRANDING & DISPLAY
# ═══════════════════════════════════════════════════════════════

BANNER_ART = """[bright_cyan]
   ██████╗██╗  ██╗     ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗
  ██╔════╝██║ ██╔╝     ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║
  ██║     █████╔╝█████╗██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║
  ██║     ██╔═██╗╚════╝██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║
  ╚██████╗██║  ██╗     ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║
   ╚═════╝╚═╝  ╚═╝     ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝╚═╝  ╚═══╝[/]"""

def show_banner():
    """Display the main banner with author info."""
    console.clear()
    console.print(BANNER_ART)
    console.print()
    info_table = Table(show_header=False, box=None, padding=(0, 2), expand=True)
    info_table.add_column(justify="center")
    info_table.add_row(f"[{C_WHITE}]━━━ Advanced OSINT Reconnaissance Framework ━━━[/]")
    info_table.add_row(f"[{C_DIM}]v{TOOL_VERSION} {TOOL_CODENAME}[/]")
    console.print(info_table)
    console.print()

    author_panel = Panel(
        f"[{C_CYAN}]Author[/]  : [{C_WHITE}]{__author__}[/]\n"
        f"[{C_CYAN}]GitHub[/]  : [{C_BLUE}]{__github__}[/]\n"
        f"[{C_CYAN}]Web[/]     : [{C_BLUE}]{__website__}[/]\n"
        f"[{C_CYAN}]Insta[/]   : [{C_PURPLE}]{__instagram__}[/]\n"
        f"[{C_CYAN}]YouTube[/] : [{C_RED}]{__youtube__}[/]\n"
        f"[{C_CYAN}]Award[/]   : [{C_YELLOW}]🏆 Best Arctic Coder — India Book Record 2023[/]",
        title=f"[{C_CYAN}]⬡ CyberKallan[/]",
        border_style=C_CYAN,
        padding=(0, 2),
        width=66,
    )
    console.print(Align.center(author_panel))
    console.print()

def show_system_info():
    """Display system information bar."""
    os_name = platform.system()
    os_ver = platform.release()
    py_ver = platform.python_version()
    hostname = socket.gethostname()
    arch = platform.machine()

    sys_text = (
        f"[{C_DIM}]OS:[/] [{C_GREEN}]{os_name} {os_ver}[/]  "
        f"[{C_DIM}]Arch:[/] [{C_GREEN}]{arch}[/]  "
        f"[{C_DIM}]Python:[/] [{C_GREEN}]{py_ver}[/]  "
        f"[{C_DIM}]Host:[/] [{C_GREEN}]{hostname}[/]"
    )
    console.print(Panel(sys_text, style=C_DIM, padding=(0, 1)))
    console.print()


# ═══════════════════════════════════════════════════════════════
#  SECTION 4: UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════

def create_session(config):
    """Create a requests session with retries and custom settings."""
    session = requests.Session()
    retries = Retry(total=2, backoff_factor=0.3, status_forcelist=[500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retries, pool_connections=20, pool_maxsize=20)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    session.headers.update({"User-Agent": config["user_agent"]})
    session.verify = False
    if config.get("proxy"):
        session.proxies = {"http": config["proxy"], "https": config["proxy"]}
    return session

def resolve_target(target):
    """Resolve a domain to its IP address."""
    try:
        return socket.gethostbyname(target)
    except socket.gaierror:
        return None

def is_ip(target):
    """Check if the target is an IP address."""
    try:
        socket.inet_aton(target)
        return True
    except socket.error:
        return False

def safe_request(session, url, method="GET", timeout=5, **kwargs):
    """Make a safe HTTP request with error handling."""
    try:
        resp = session.request(method, url, timeout=timeout, allow_redirects=True, **kwargs)
        return resp
    except Exception:
        return None

def format_duration(seconds):
    """Format seconds into human-readable duration."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        m, s = divmod(seconds, 60)
        return f"{int(m)}m {int(s)}s"
    else:
        h, rem = divmod(seconds, 3600)
        m, s = divmod(rem, 60)
        return f"{int(h)}h {int(m)}m {int(s)}s"


# ═══════════════════════════════════════════════════════════════
#  SECTION 5: SCANNING MODULES
# ═══════════════════════════════════════════════════════════════

class ScanEngine:
    """Main scanning engine with all 20+ modules."""

    def __init__(self, target, config=None):
        self.target = target.strip().lower().replace("http://", "").replace("https://", "").rstrip("/")
        self.config = {**DEFAULT_CONFIG, **(config or {})}
        self.session = create_session(self.config)
        self.ip = resolve_target(self.target)
        self.results = OrderedDict()
        self.start_time = time.time()
        self.scan_time = 0
        self.issues = []
        self.positives = []

        # Suppress SSL warnings
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    # ──────────────────────────────────────
    #  MODULE 1: IP Intelligence
    # ──────────────────────────────────────
    def scan_ip_intel(self):
        """IP geolocation, ISP, ASN, proxy/VPN detection."""
        console.print(f"\n[{C_CYAN}][MODULE 01][/] [{C_WHITE}]IP Intelligence[/]")
        try:
            lookup_target = self.ip or self.target
            resp = self.session.get(
                f"http://ip-api.com/json/{lookup_target}?fields=66846719",
                timeout=self.config["timeout"]
            )
            data = resp.json()
            if data.get("status") == "fail":
                console.print(f"  [{C_RED}]✗ Failed: {data.get('message')}[/]")
                return None

            table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
            table.add_column("Field", style=C_DIM, width=16)
            table.add_column("Value", style=C_WHITE)

            table.add_row("IP Address", f"[{C_CYAN}]{data.get('query', 'N/A')}[/]")
            table.add_row("ISP", data.get("isp", "N/A"))
            table.add_row("Organization", data.get("org", "N/A"))
            table.add_row("ASN", data.get("as", "N/A"))
            table.add_row("Location", f"{data.get('city', '?')}, {data.get('regionName', '?')}, {data.get('country', '?')}")
            table.add_row("Coordinates", f"{data.get('lat', '?')}, {data.get('lon', '?')}")
            table.add_row("Timezone", data.get("timezone", "N/A"))
            table.add_row("Zip Code", data.get("zip", "N/A"))

            proxy_status = f"[{C_RED}]⚠ DETECTED[/]" if data.get("proxy") else f"[{C_GREEN}]✓ None[/]"
            table.add_row("Proxy/VPN", proxy_status)
            hosting = f"[{C_YELLOW}]Datacenter[/]" if data.get("hosting") else f"[{C_GREEN}]Residential[/]"
            table.add_row("Hosting", hosting)

            console.print(Panel(table, title=f"[{C_CYAN}]IP Intelligence[/]", border_style=C_DIM, padding=(0, 1)))

            if data.get("proxy"):
                self.issues.append("Proxy/VPN detected on target IP")
            self.positives.append(f"IP resolved: {data.get('query')}")

            self.results["ip_intel"] = data
            return data
        except Exception as e:
            console.print(f"  [{C_RED}]✗ Error: {e}[/]")
            self.issues.append("IP Intelligence module failed")
            return None

    # ──────────────────────────────────────
    #  MODULE 2: WHOIS Lookup
    # ──────────────────────────────────────
    def scan_whois(self):
        """WHOIS domain registration information."""
        console.print(f"\n[{C_CYAN}][MODULE 02][/] [{C_WHITE}]WHOIS Lookup[/]")
        if is_ip(self.target):
            console.print(f"  [{C_YELLOW}]⚡ Skipping WHOIS for IP target[/]")
            return None
        try:
            w = python_whois.whois(self.target)
            table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
            table.add_column("Field", style=C_DIM, width=18)
            table.add_column("Value", style=C_WHITE)

            registrar = w.registrar if w.registrar else "N/A"
            table.add_row("Registrar", str(registrar))

            creation = w.creation_date
            if isinstance(creation, list): creation = creation[0]
            table.add_row("Created", str(creation) if creation else "N/A")

            expiry = w.expiration_date
            if isinstance(expiry, list): expiry = expiry[0]
            table.add_row("Expires", str(expiry) if expiry else "N/A")

            updated = w.updated_date
            if isinstance(updated, list): updated = updated[0]
            table.add_row("Updated", str(updated) if updated else "N/A")

            ns = w.name_servers
            if ns:
                if isinstance(ns, list):
                    ns = list(set([n.lower() for n in ns]))
                    for i, n in enumerate(ns[:5]):
                        table.add_row("Nameserver" if i == 0 else "", n)
                else:
                    table.add_row("Nameserver", str(ns))

            org = w.org if hasattr(w, 'org') and w.org else "N/A"
            table.add_row("Organization", str(org))

            table.add_row("DNSSEC", str(w.dnssec) if hasattr(w, 'dnssec') and w.dnssec else "N/A")

            console.print(Panel(table, title=f"[{C_CYAN}]WHOIS[/]", border_style=C_DIM, padding=(0, 1)))

            # Check expiry
            if expiry and isinstance(expiry, datetime):
                days_left = (expiry - datetime.now()).days
                if days_left < 30:
                    self.issues.append(f"Domain expires in {days_left} days!")
                else:
                    self.positives.append(f"Domain valid for {days_left} days")

            self.results["whois"] = {
                "registrar": str(registrar),
                "creation_date": str(creation),
                "expiration_date": str(expiry),
                "name_servers": ns if isinstance(ns, list) else [str(ns)] if ns else [],
                "organization": str(org),
            }
            return self.results["whois"]
        except Exception as e:
            console.print(f"  [{C_RED}]✗ WHOIS failed: {e}[/]")
            self.issues.append("WHOIS lookup failed")
            return None

    # ──────────────────────────────────────
    #  MODULE 3: DNS Enumeration
    # ──────────────────────────────────────
    def scan_dns(self):
        """Enumerate all DNS record types."""
        console.print(f"\n[{C_CYAN}][MODULE 03][/] [{C_WHITE}]DNS Enumeration[/]")
        record_types = ["A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA", "SRV", "CAA", "PTR"]
        dns_results = {}

        table = Table(box=box.SIMPLE, padding=(0, 2))
        table.add_column("Type", style=C_PURPLE, width=8, justify="center")
        table.add_column("Record", style=C_WHITE)
        table.add_column("TTL", style=C_DIM, width=8, justify="right")

        total_records = 0
        for rtype in record_types:
            try:
                if self.config.get("stealth_mode"):
                    time.sleep(0.2)
                answers = dns.resolver.resolve(self.target, rtype, lifetime=self.config["timeout"])
                records = []
                for rdata in answers:
                    record_str = str(rdata).rstrip(".")
                    records.append(record_str)
                    table.add_row(rtype, record_str, str(answers.rrset.ttl))
                    total_records += 1
                dns_results[rtype] = records
            except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.exception.DNSException):
                pass
            except Exception:
                pass

        if total_records > 0:
            console.print(Panel(table, title=f"[{C_CYAN}]DNS Records ({total_records})[/]", border_style=C_DIM, padding=(0, 1)))
        else:
            console.print(f"  [{C_YELLOW}]⚡ No DNS records found[/]")

        # Check for SPF/DMARC
        txt_records = dns_results.get("TXT", [])
        if any("v=spf1" in t for t in txt_records):
            self.positives.append("SPF record present")
        else:
            self.issues.append("No SPF record found")
        if any("v=DMARC1" in t for t in txt_records):
            self.positives.append("DMARC record present")
        else:
            self.issues.append("No DMARC record found")
        if dns_results.get("AAAA"):
            self.positives.append("IPv6 support (AAAA)")

        self.results["dns"] = dns_results
        return dns_results

    # ──────────────────────────────────────
    #  MODULE 4: Reverse DNS
    # ──────────────────────────────────────
    def scan_reverse_dns(self):
        """Reverse DNS lookup."""
        console.print(f"\n[{C_CYAN}][MODULE 04][/] [{C_WHITE}]Reverse DNS[/]")
        ip = self.ip or self.target
        try:
            hostname, aliases, _ = socket.gethostbyaddr(ip)
            table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
            table.add_column("Field", style=C_DIM, width=14)
            table.add_column("Value", style=C_WHITE)
            table.add_row("IP", f"[{C_CYAN}]{ip}[/]")
            table.add_row("Hostname", f"[{C_GREEN}]{hostname}[/]")
            for alias in aliases:
                table.add_row("Alias", alias)
            console.print(Panel(table, title=f"[{C_CYAN}]Reverse DNS[/]", border_style=C_DIM, padding=(0, 1)))
            self.results["reverse_dns"] = {"ip": ip, "hostname": hostname, "aliases": aliases}
            self.positives.append(f"Reverse DNS: {hostname}")
            return self.results["reverse_dns"]
        except Exception as e:
            console.print(f"  [{C_YELLOW}]⚡ Reverse DNS failed: {e}[/]")
            self.issues.append("No reverse DNS record")
            return None

    # ──────────────────────────────────────
    #  MODULE 5: Subdomain Discovery
    # ──────────────────────────────────────
    def scan_subdomains(self):
        """Subdomain discovery via CT logs + brute force."""
        console.print(f"\n[{C_CYAN}][MODULE 05][/] [{C_WHITE}]Subdomain Discovery[/]")
        if is_ip(self.target):
            console.print(f"  [{C_YELLOW}]⚡ Skipping for IP target[/]")
            return None

        subdomains = set()

        # Phase 1: Certificate Transparency
        console.print(f"  [{C_DIM}]→ Querying certificate transparency logs...[/]")
        try:
            resp = self.session.get(
                f"https://crt.sh/?q=%25.{self.target}&output=json",
                timeout=15
            )
            if resp.ok:
                data = resp.json()
                for entry in data:
                    names = entry.get("name_value", "").split("\n")
                    for name in names:
                        name = name.strip().lower()
                        if name and self.target in name and not name.startswith("*"):
                            subdomains.add(name)
                console.print(f"  [{C_GREEN}]✓ CT logs: {len(subdomains)} unique subdomains[/]")
        except Exception:
            console.print(f"  [{C_YELLOW}]⚡ CT log query failed[/]")

        # Phase 2: DNS Brute Force
        wordlist_path = Path(__file__).parent / "wordlists" / "subdomains.txt"
        if wordlist_path.exists():
            console.print(f"  [{C_DIM}]→ DNS brute-force with wordlist...[/]")
            words = wordlist_path.read_text().strip().split("\n")
            words = words[:self.config["max_subdomains_bruteforce"]]

            found = 0
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(bar_width=30),
                TaskProgressColumn(),
                TimeElapsedColumn(),
                console=console,
            ) as progress:
                task = progress.add_task(f"  Brute-forcing", total=len(words))

                def check_subdomain(word):
                    subdomain = f"{word.strip()}.{self.target}"
                    try:
                        dns.resolver.resolve(subdomain, "A", lifetime=2)
                        return subdomain
                    except Exception:
                        return None

                with concurrent.futures.ThreadPoolExecutor(max_workers=self.config["threads"]) as executor:
                    futures = {executor.submit(check_subdomain, w): w for w in words}
                    for future in concurrent.futures.as_completed(futures):
                        progress.advance(task)
                        result = future.result()
                        if result:
                            subdomains.add(result)
                            found += 1
                            if self.config.get("stealth_mode"):
                                time.sleep(self.config["stealth_delay"])

            console.print(f"  [{C_GREEN}]✓ Brute-force: {found} additional subdomains[/]")

        # Display results
        subdomains = sorted(subdomains)
        if subdomains:
            tree = Tree(f"[{C_CYAN}]{self.target}[/] — [{C_GREEN}]{len(subdomains)} subdomains[/]")
            for sub in subdomains[:50]:
                tree.add(f"[{C_WHITE}]{sub}[/]")
            if len(subdomains) > 50:
                tree.add(f"[{C_DIM}]... and {len(subdomains) - 50} more[/]")
            console.print(Panel(tree, title=f"[{C_CYAN}]Subdomains[/]", border_style=C_DIM, padding=(0, 1)))
            self.positives.append(f"{len(subdomains)} subdomains discovered")
        else:
            console.print(f"  [{C_YELLOW}]⚡ No subdomains found[/]")

        self.results["subdomains"] = subdomains
        return subdomains

    # ──────────────────────────────────────
    #  MODULE 6: Port Scanner
    # ──────────────────────────────────────
    def scan_ports(self):
        """TCP port scanner with banner grabbing."""
        console.print(f"\n[{C_CYAN}][MODULE 06][/] [{C_WHITE}]Port Scanner[/]")
        ip = self.ip
        if not ip:
            console.print(f"  [{C_RED}]✗ Cannot resolve target IP[/]")
            return None

        ports = TOP_100_PORTS
        open_ports = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(bar_width=30),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task = progress.add_task(f"  Scanning {len(ports)} ports", total=len(ports))

            def scan_port(port):
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(self.config["timeout"])
                    result = sock.connect_ex((ip, port))
                    if result == 0:
                        banner = ""
                        try:
                            if port in (80, 8080, 8000, 8888, 443, 8443):
                                pass  # Skip banner for HTTP
                            else:
                                sock.settimeout(2)
                                sock.send(b"\r\n")
                                banner = sock.recv(1024).decode("utf-8", errors="ignore").strip()[:80]
                        except Exception:
                            pass
                        service = PORT_SERVICES.get(port, "Unknown")
                        sock.close()
                        return {"port": port, "state": "open", "service": service, "banner": banner}
                    sock.close()
                except Exception:
                    pass
                return None

            with concurrent.futures.ThreadPoolExecutor(max_workers=self.config["threads"]) as executor:
                futures = {executor.submit(scan_port, p): p for p in ports}
                for future in concurrent.futures.as_completed(futures):
                    progress.advance(task)
                    result = future.result()
                    if result:
                        open_ports.append(result)

        open_ports.sort(key=lambda x: x["port"])

        if open_ports:
            table = Table(box=box.SIMPLE, padding=(0, 2))
            table.add_column("Port", style=C_CYAN, width=8, justify="center")
            table.add_column("State", style=C_GREEN, width=8, justify="center")
            table.add_column("Service", style=C_WHITE, width=14)
            table.add_column("Banner", style=C_DIM)

            for p in open_ports:
                table.add_row(
                    str(p["port"]),
                    f"[{C_GREEN}]OPEN[/]",
                    p["service"],
                    p["banner"][:50] if p["banner"] else "—"
                )

            console.print(Panel(table, title=f"[{C_CYAN}]Open Ports ({len(open_ports)})[/]", border_style=C_DIM, padding=(0, 1)))
            self.positives.append(f"{len(open_ports)} open ports found")

            # Flag risky ports
            risky = [p for p in open_ports if p["port"] in (21, 23, 3389, 5900, 27017, 6379)]
            for r in risky:
                self.issues.append(f"Risky port open: {r['port']} ({r['service']})")
        else:
            console.print(f"  [{C_YELLOW}]⚡ No open ports found (or filtered)[/]")

        self.results["ports"] = open_ports
        return open_ports

    # ──────────────────────────────────────
    #  MODULE 7: SSL/TLS Analysis
    # ──────────────────────────────────────
    def scan_ssl(self):
        """SSL/TLS certificate and cipher analysis."""
        console.print(f"\n[{C_CYAN}][MODULE 07][/] [{C_WHITE}]SSL/TLS Analysis[/]")
        if is_ip(self.target):
            hostname = self.target
        else:
            hostname = self.target

        try:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE

            with socket.create_connection((hostname, 443), timeout=self.config["timeout"]) as sock:
                with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert(binary_form=True)
                    cipher = ssock.cipher()
                    tls_version = ssock.version()

            # Decode certificate
            import ssl as ssl_module
            pem_cert = ssl_module.DER_cert_to_PEM_cert(cert)

            # Get certificate details using another connection with verification
            ctx2 = ssl.create_default_context()
            try:
                with socket.create_connection((hostname, 443), timeout=self.config["timeout"]) as sock2:
                    with ctx2.wrap_socket(sock2, server_hostname=hostname) as ssock2:
                        cert_info = ssock2.getpeercert()
                        is_valid = True
            except ssl.SSLCertVerificationError:
                cert_info = None
                is_valid = False
            except Exception:
                cert_info = None
                is_valid = False

            table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
            table.add_column("Field", style=C_DIM, width=16)
            table.add_column("Value", style=C_WHITE)

            status = f"[{C_GREEN}]✓ VALID[/]" if is_valid else f"[{C_RED}]✗ INVALID[/]"
            table.add_row("Status", status)
            table.add_row("TLS Version", f"[{C_CYAN}]{tls_version}[/]")
            table.add_row("Cipher", f"{cipher[0]}" if cipher else "N/A")
            table.add_row("Key Size", f"{cipher[2]} bits" if cipher else "N/A")

            if cert_info:
                subject = dict(x[0] for x in cert_info.get("subject", ()))
                issuer = dict(x[0] for x in cert_info.get("issuer", ()))
                table.add_row("Subject", subject.get("commonName", "N/A"))
                table.add_row("Issuer", issuer.get("organizationName", issuer.get("commonName", "N/A")))
                table.add_row("Valid From", cert_info.get("notBefore", "N/A"))
                table.add_row("Expires", cert_info.get("notAfter", "N/A"))
                table.add_row("Serial #", cert_info.get("serialNumber", "N/A")[:30])

                # SANs
                sans = cert_info.get("subjectAltName", ())
                san_list = [s[1] for s in sans[:5]]
                if san_list:
                    table.add_row("SANs", ", ".join(san_list))

                # Days until expiry
                try:
                    expiry = datetime.strptime(cert_info["notAfter"], "%b %d %H:%M:%S %Y %Z")
                    days_left = (expiry - datetime.utcnow()).days
                    if days_left < 0:
                        table.add_row("Expiry", f"[{C_RED}]EXPIRED {abs(days_left)} days ago[/]")
                        self.issues.append("SSL certificate is EXPIRED")
                    elif days_left < 30:
                        table.add_row("Days Left", f"[{C_RED}]{days_left} days[/]")
                        self.issues.append(f"SSL expires in {days_left} days")
                    elif days_left < 90:
                        table.add_row("Days Left", f"[{C_YELLOW}]{days_left} days[/]")
                    else:
                        table.add_row("Days Left", f"[{C_GREEN}]{days_left} days[/]")
                        self.positives.append(f"SSL valid for {days_left} days")
                except Exception:
                    pass

            if is_valid:
                self.positives.append("Valid SSL certificate")
            else:
                self.issues.append("SSL certificate validation failed")

            # Check TLS version
            if tls_version and "1.0" in tls_version:
                self.issues.append("Outdated TLS 1.0 in use")
            elif tls_version and "1.1" in tls_version:
                self.issues.append("Outdated TLS 1.1 in use")

            console.print(Panel(table, title=f"[{C_CYAN}]SSL/TLS[/]", border_style=C_DIM, padding=(0, 1)))

            self.results["ssl"] = {
                "valid": is_valid,
                "tls_version": tls_version,
                "cipher": cipher[0] if cipher else None,
                "key_size": cipher[2] if cipher else None,
            }
            return self.results["ssl"]
        except ConnectionRefusedError:
            console.print(f"  [{C_YELLOW}]⚡ Port 443 closed — No SSL/TLS[/]")
            self.issues.append("No SSL/TLS (port 443 closed)")
            return None
        except Exception as e:
            console.print(f"  [{C_RED}]✗ SSL scan failed: {e}[/]")
            return None

    # ──────────────────────────────────────
    #  MODULE 8: Security Headers
    # ──────────────────────────────────────
    def scan_headers(self):
        """Analyze HTTP security headers."""
        console.print(f"\n[{C_CYAN}][MODULE 08][/] [{C_WHITE}]Security Headers[/]")
        for scheme in ["https", "http"]:
            url = f"{scheme}://{self.target}"
            resp = safe_request(self.session, url, timeout=self.config["timeout"])
            if resp is not None:
                break
        else:
            console.print(f"  [{C_RED}]✗ Cannot reach target via HTTP/HTTPS[/]")
            return None

        headers = resp.headers
        results = {}
        present = 0

        table = Table(box=box.SIMPLE, padding=(0, 2))
        table.add_column("Header", style=C_WHITE, width=32)
        table.add_column("Status", width=10, justify="center")
        table.add_column("Info", style=C_DIM)

        for header_name, short, desc in SECURITY_HEADERS:
            found = header_name.lower() in [h.lower() for h in headers]
            results[header_name] = found
            if found:
                present += 1
                table.add_row(header_name, f"[{C_GREEN}]✓ SET[/]", desc)
            else:
                table.add_row(header_name, f"[{C_RED}]✗ MISS[/]", desc)

        score = round((present / len(SECURITY_HEADERS)) * 100)

        # Score bar
        if score >= 70:
            score_color = C_GREEN
        elif score >= 40:
            score_color = C_YELLOW
        else:
            score_color = C_RED

        bar_filled = int(score / 5)
        bar = f"[{score_color}]{'█' * bar_filled}[/][{C_DIM}]{'░' * (20 - bar_filled)}[/] [{score_color}]{score}%[/]"

        table.add_row("", "", "")
        table.add_row("SCORE", bar, f"{present}/{len(SECURITY_HEADERS)} headers")

        # Extra info
        server = headers.get("server", "N/A")
        table.add_row("", "", "")
        table.add_row("Server", f"[{C_CYAN}]{server}[/]", "")

        powered = headers.get("x-powered-by", None)
        if powered:
            table.add_row("X-Powered-By", f"[{C_YELLOW}]{powered}[/]", "Info leakage")
            self.issues.append(f"X-Powered-By header reveals: {powered}")

        console.print(Panel(table, title=f"[{C_CYAN}]Security Headers[/]", border_style=C_DIM, padding=(0, 1)))

        if score < 40:
            self.issues.append(f"Poor security headers ({score}%)")
        elif score < 70:
            self.issues.append(f"Moderate security headers ({score}%)")
        else:
            self.positives.append(f"Good security headers ({score}%)")

        self.results["headers"] = {"results": results, "score": score, "server": server}
        return self.results["headers"]

    # ──────────────────────────────────────
    #  MODULE 9: WAF Detection
    # ──────────────────────────────────────
    def scan_waf(self):
        """Detect Web Application Firewalls."""
        console.print(f"\n[{C_CYAN}][MODULE 09][/] [{C_WHITE}]WAF Detection[/]")
        detected_wafs = []

        for scheme in ["https", "http"]:
            resp = safe_request(self.session, f"{scheme}://{self.target}", timeout=self.config["timeout"])
            if resp is not None:
                break
        else:
            console.print(f"  [{C_RED}]✗ Cannot reach target[/]")
            return None

        headers_str = str(resp.headers).lower()
        cookies_str = str(resp.cookies).lower()
        body_str = resp.text[:5000].lower() if resp.text else ""
        combined = headers_str + cookies_str + body_str

        for waf_name, signatures in WAF_SIGNATURES.items():
            for sig in signatures:
                if sig.lower() in combined:
                    detected_wafs.append(waf_name)
                    break

        detected_wafs = list(set(detected_wafs))

        if detected_wafs:
            for waf in detected_wafs:
                console.print(f"  [{C_YELLOW}]⚡ WAF Detected: [{C_RED}]{waf}[/]")
            self.issues.append(f"WAF detected: {', '.join(detected_wafs)}")
        else:
            console.print(f"  [{C_GREEN}]✓ No WAF detected[/]")
            self.positives.append("No WAF detected")

        self.results["waf"] = detected_wafs
        return detected_wafs

    # ──────────────────────────────────────
    #  MODULE 10: Technology Detection
    # ──────────────────────────────────────
    def scan_tech(self):
        """Detect technologies, CMS, frameworks."""
        console.print(f"\n[{C_CYAN}][MODULE 10][/] [{C_WHITE}]Technology Detection[/]")

        for scheme in ["https", "http"]:
            resp = safe_request(self.session, f"{scheme}://{self.target}", timeout=self.config["timeout"])
            if resp is not None:
                break
        else:
            console.print(f"  [{C_RED}]✗ Cannot reach target[/]")
            return None

        detected = []
        headers = {k.lower(): v.lower() for k, v in resp.headers.items()}
        body = resp.text[:20000].lower() if resp.text else ""

        for tech_name, sigs in TECH_SIGNATURES.items():
            found = False
            # Check headers
            for h in sigs.get("headers", []):
                if h in headers:
                    if tech_name in ("Nginx", "Apache", "IIS"):
                        if tech_name.lower() in headers.get("server", ""):
                            found = True
                    elif tech_name == "PHP":
                        if "php" in headers.get("x-powered-by", ""):
                            found = True
                    elif tech_name == "ASP.NET":
                        if "asp" in headers.get("x-powered-by", "") or "x-aspnet-version" in headers:
                            found = True
                    elif tech_name == "Express.js":
                        if "express" in headers.get("x-powered-by", ""):
                            found = True
                    else:
                        found = True
            # Check body
            for b in sigs.get("body", []):
                if b in body:
                    found = True
                    break
            if found:
                detected.append(tech_name)

        if detected:
            table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
            table.add_column("Category", style=C_DIM, width=12)
            table.add_column("Technology", style=C_WHITE)

            categories = {
                "Server": ["Nginx", "Apache", "IIS"],
                "Language": ["PHP", "ASP.NET"],
                "CMS": ["WordPress", "Joomla", "Drupal"],
                "Framework": ["React", "Angular", "Vue.js", "Next.js", "Laravel", "Django", "Express.js", "jQuery", "Bootstrap"],
                "CDN/WAF": ["Cloudflare"],
                "Analytics": ["Google Analytics", "reCAPTCHA"],
            }

            for cat, techs in categories.items():
                matched = [t for t in detected if t in techs]
                if matched:
                    table.add_row(cat, f"[{C_CYAN}]{', '.join(matched)}[/]")

            console.print(Panel(table, title=f"[{C_CYAN}]Technologies ({len(detected)})[/]", border_style=C_DIM, padding=(0, 1)))
            self.positives.append(f"{len(detected)} technologies detected")
        else:
            console.print(f"  [{C_YELLOW}]⚡ No common technologies detected[/]")

        self.results["technologies"] = detected
        return detected

    # ──────────────────────────────────────
    #  MODULE 11: HTTP Methods
    # ──────────────────────────────────────
    def scan_http_methods(self):
        """Test allowed HTTP methods."""
        console.print(f"\n[{C_CYAN}][MODULE 11][/] [{C_WHITE}]HTTP Methods[/]")
        methods = ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD", "TRACE"]
        allowed = []

        for scheme in ["https", "http"]:
            url = f"{scheme}://{self.target}"
            success = False
            for method in methods:
                try:
                    resp = self.session.request(method, url, timeout=self.config["timeout"], allow_redirects=False)
                    if resp.status_code < 500:
                        allowed.append({"method": method, "status": resp.status_code})
                        success = True
                except Exception:
                    pass
            if success:
                break

        if allowed:
            table = Table(box=box.SIMPLE, padding=(0, 2))
            table.add_column("Method", style=C_CYAN, width=10, justify="center")
            table.add_column("Status", width=8, justify="center")
            table.add_column("Risk", width=10)

            risky_methods = ["PUT", "DELETE", "TRACE", "PATCH"]
            for m in allowed:
                risk = f"[{C_RED}]HIGH[/]" if m["method"] in risky_methods else f"[{C_GREEN}]LOW[/]"
                table.add_row(m["method"], str(m["status"]), risk)
                if m["method"] in risky_methods and m["status"] < 400:
                    self.issues.append(f"Risky HTTP method enabled: {m['method']}")

            console.print(Panel(table, title=f"[{C_CYAN}]HTTP Methods[/]", border_style=C_DIM, padding=(0, 1)))
        return allowed

    # ──────────────────────────────────────
    #  MODULE 12: Directory Scanner
    # ──────────────────────────────────────
    def scan_directories(self):
        """Brute-force common directories and files."""
        console.print(f"\n[{C_CYAN}][MODULE 12][/] [{C_WHITE}]Directory Scanner[/]")

        # Use custom wordlist or built-in
        wordlist_path = Path(__file__).parent / "wordlists" / "directories.txt"
        if wordlist_path.exists():
            dirs = wordlist_path.read_text().strip().split("\n")
        else:
            dirs = COMMON_DIRS

        dirs = dirs[:self.config["max_directory_bruteforce"]]
        found_dirs = []

        # Determine base URL
        base_url = None
        for scheme in ["https", "http"]:
            resp = safe_request(self.session, f"{scheme}://{self.target}", timeout=3)
            if resp is not None:
                base_url = f"{scheme}://{self.target}"
                break

        if not base_url:
            console.print(f"  [{C_RED}]✗ Cannot reach target[/]")
            return None

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(bar_width=30),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task = progress.add_task(f"  Scanning {len(dirs)} paths", total=len(dirs))

            def check_dir(directory):
                url = f"{base_url}/{directory}"
                try:
                    resp = self.session.get(url, timeout=3, allow_redirects=False)
                    if resp.status_code in (200, 301, 302, 403):
                        return {"path": f"/{directory}", "status": resp.status_code, "size": len(resp.content)}
                except Exception:
                    pass
                return None

            with concurrent.futures.ThreadPoolExecutor(max_workers=min(30, self.config["threads"])) as executor:
                futures = {executor.submit(check_dir, d): d for d in dirs}
                for future in concurrent.futures.as_completed(futures):
                    progress.advance(task)
                    result = future.result()
                    if result:
                        found_dirs.append(result)

        found_dirs.sort(key=lambda x: x["status"])

        if found_dirs:
            table = Table(box=box.SIMPLE, padding=(0, 2))
            table.add_column("Path", style=C_WHITE)
            table.add_column("Status", width=8, justify="center")
            table.add_column("Size", style=C_DIM, width=10, justify="right")

            for d in found_dirs:
                status_color = C_GREEN if d["status"] == 200 else C_YELLOW if d["status"] in (301, 302) else C_RED
                table.add_row(d["path"], f"[{status_color}]{d['status']}[/]", f"{d['size']}B")

            console.print(Panel(table, title=f"[{C_CYAN}]Found Paths ({len(found_dirs)})[/]", border_style=C_DIM, padding=(0, 1)))

            # Flag sensitive paths
            sensitive = [d for d in found_dirs if d["status"] == 200 and any(
                s in d["path"].lower() for s in [".git", ".env", "admin", "backup", "phpinfo", "debug", ".svn", "config"]
            )]
            for s in sensitive:
                self.issues.append(f"Sensitive path exposed: {s['path']}")
        else:
            console.print(f"  [{C_YELLOW}]⚡ No common paths found[/]")

        self.results["directories"] = found_dirs
        return found_dirs

    # ──────────────────────────────────────
    #  MODULE 13: Robots.txt & Sitemap
    # ──────────────────────────────────────
    def scan_robots(self):
        """Parse robots.txt and sitemap.xml."""
        console.print(f"\n[{C_CYAN}][MODULE 13][/] [{C_WHITE}]Robots.txt & Sitemap[/]")
        results = {"robots": None, "sitemaps": [], "disallowed": []}

        for scheme in ["https", "http"]:
            resp = safe_request(self.session, f"{scheme}://{self.target}/robots.txt", timeout=self.config["timeout"])
            if resp and resp.status_code == 200 and "user-agent" in resp.text.lower():
                results["robots"] = resp.text
                lines = resp.text.split("\n")
                for line in lines:
                    line = line.strip()
                    if line.lower().startswith("disallow:"):
                        path = line.split(":", 1)[1].strip()
                        if path and path != "/":
                            results["disallowed"].append(path)
                    elif line.lower().startswith("sitemap:"):
                        results["sitemaps"].append(line.split(":", 1)[1].strip())

                console.print(f"  [{C_GREEN}]✓ robots.txt found[/]")
                if results["disallowed"]:
                    tree = Tree(f"[{C_CYAN}]Disallowed Paths ({len(results['disallowed'])})[/]")
                    for p in results["disallowed"][:20]:
                        tree.add(f"[{C_WHITE}]{p}[/]")
                    console.print(tree)
                if results["sitemaps"]:
                    for s in results["sitemaps"]:
                        console.print(f"  [{C_DIM}]Sitemap:[/] [{C_BLUE}]{s}[/]")
                break
        else:
            console.print(f"  [{C_YELLOW}]⚡ No robots.txt found[/]")

        self.results["robots"] = results
        return results

    # ──────────────────────────────────────
    #  MODULE 14: Email Harvester
    # ──────────────────────────────────────
    def scan_emails(self):
        """Extract email addresses from target pages."""
        console.print(f"\n[{C_CYAN}][MODULE 14][/] [{C_WHITE}]Email Harvester[/]")
        emails = set()

        pages = ["/", "/contact", "/about", "/team", "/privacy", "/legal"]

        for page in pages:
            for scheme in ["https", "http"]:
                resp = safe_request(self.session, f"{scheme}://{self.target}{page}", timeout=5)
                if resp and resp.status_code == 200:
                    found = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', resp.text)
                    emails.update(found)
                    break

        emails = sorted(emails)
        if emails:
            for email in emails:
                console.print(f"  [{C_GREEN}]✓[/] [{C_WHITE}]{email}[/]")
            self.positives.append(f"{len(emails)} email(s) harvested")
        else:
            console.print(f"  [{C_YELLOW}]⚡ No emails found on target pages[/]")

        self.results["emails"] = emails
        return emails

    # ──────────────────────────────────────
    #  MODULE 15: Cookie Analysis
    # ──────────────────────────────────────
    def scan_cookies(self):
        """Analyze cookie security flags."""
        console.print(f"\n[{C_CYAN}][MODULE 15][/] [{C_WHITE}]Cookie Analysis[/]")

        for scheme in ["https", "http"]:
            resp = safe_request(self.session, f"{scheme}://{self.target}", timeout=self.config["timeout"])
            if resp is not None:
                break
        else:
            console.print(f"  [{C_RED}]✗ Cannot reach target[/]")
            return None

        cookies = resp.cookies
        set_cookies = resp.headers.get("set-cookie", "")

        if not cookies and not set_cookies:
            console.print(f"  [{C_DIM}]No cookies set by target[/]")
            return None

        table = Table(box=box.SIMPLE, padding=(0, 2))
        table.add_column("Cookie", style=C_WHITE, width=24)
        table.add_column("Secure", width=8, justify="center")
        table.add_column("HttpOnly", width=10, justify="center")
        table.add_column("SameSite", width=10, justify="center")

        cookie_issues = []
        for cookie in cookies:
            secure = "✓" if cookie.secure else "✗"
            secure_color = C_GREEN if cookie.secure else C_RED
            httponly = "—"
            samesite = "—"

            # Check Set-Cookie header for flags
            if set_cookies:
                header_lower = set_cookies.lower()
                if cookie.name.lower() in header_lower:
                    httponly = "✓" if "httponly" in header_lower else "✗"
                    if "samesite=strict" in header_lower:
                        samesite = "Strict"
                    elif "samesite=lax" in header_lower:
                        samesite = "Lax"
                    elif "samesite=none" in header_lower:
                        samesite = "None"

            httponly_color = C_GREEN if httponly == "✓" else C_RED if httponly == "✗" else C_DIM
            samesite_color = C_GREEN if samesite in ("Strict", "Lax") else C_YELLOW if samesite == "None" else C_DIM

            table.add_row(
                cookie.name[:24],
                f"[{secure_color}]{secure}[/]",
                f"[{httponly_color}]{httponly}[/]",
                f"[{samesite_color}]{samesite}[/]"
            )

            if not cookie.secure:
                cookie_issues.append(f"Cookie '{cookie.name}' missing Secure flag")

        console.print(Panel(table, title=f"[{C_CYAN}]Cookies[/]", border_style=C_DIM, padding=(0, 1)))

        for issue in cookie_issues[:3]:
            self.issues.append(issue)

        self.results["cookies"] = [{"name": c.name, "secure": c.secure, "domain": c.domain} for c in cookies]
        return self.results["cookies"]

    # ──────────────────────────────────────
    #  MODULE 16: Link Extractor
    # ──────────────────────────────────────
    def scan_links(self):
        """Extract and categorize links from the target."""
        console.print(f"\n[{C_CYAN}][MODULE 16][/] [{C_WHITE}]Link Extractor[/]")

        for scheme in ["https", "http"]:
            resp = safe_request(self.session, f"{scheme}://{self.target}", timeout=self.config["timeout"])
            if resp and resp.status_code == 200:
                break
        else:
            console.print(f"  [{C_RED}]✗ Cannot reach target[/]")
            return None

        # Extract links
        href_pattern = re.compile(r'href=["\']([^"\']+)["\']', re.IGNORECASE)
        src_pattern = re.compile(r'src=["\']([^"\']+)["\']', re.IGNORECASE)

        all_links = set(href_pattern.findall(resp.text) + src_pattern.findall(resp.text))

        internal = set()
        external = set()
        js_files = set()
        css_files = set()

        for link in all_links:
            if link.startswith("#") or link.startswith("javascript:") or link.startswith("data:"):
                continue
            if link.endswith(".js"):
                js_files.add(link)
            elif link.endswith(".css"):
                css_files.add(link)

            if link.startswith("/") or self.target in link:
                internal.add(link)
            elif link.startswith("http"):
                external.add(link)

        console.print(f"  [{C_GREEN}]Internal links:[/] {len(internal)}")
        console.print(f"  [{C_BLUE}]External links:[/] {len(external)}")
        console.print(f"  [{C_YELLOW}]JS files:[/] {len(js_files)}")
        console.print(f"  [{C_PURPLE}]CSS files:[/] {len(css_files)}")

        # Show social media links
        social = [l for l in external if any(s in l for s in ["facebook", "twitter", "instagram", "linkedin", "youtube", "github", "tiktok"])]
        if social:
            console.print(f"\n  [{C_CYAN}]Social Media:[/]")
            for s in social[:10]:
                console.print(f"    [{C_DIM}]→[/] [{C_BLUE}]{s}[/]")

        self.results["links"] = {
            "internal": len(internal),
            "external": len(external),
            "js_files": list(js_files)[:20],
            "social": social,
        }
        return self.results["links"]


    # ──────────────────────────────────────
    #  MODULE 17: IMAGE EXTRACTOR
    # ──────────────────────────────────────
    def scan_images(self):
        """Extract and download images from the target."""
        console.print(f"\n[{C_CYAN}][MODULE 17][/] [{C_WHITE}]Image Extractor[/]")
        images = []
        try:
            res = safe_request(self.session, f"http://{self.target}", timeout=self.config["timeout"])
            if not res or res.status_code != 200:
                console.print(f"  [{C_RED}]✗ Could not fetch main page for image extraction[/]")
                return images

            img_tags = re.findall(r'<img[^>]+src=["\'](.*?)["\']', res.text, re.IGNORECASE)
            
            # Filter and deduplicate
            valid_urls = []
            for src in set(img_tags):
                if src.startswith('data:'):
                    continue
                if src.startswith('//'):
                    url = f"http:{src}"
                elif src.startswith('/'):
                    url = f"http://{self.target}{src}"
                elif not src.startswith('http'):
                    url = f"http://{self.target}/{src}"
                else:
                    url = src
                valid_urls.append(url)

            if not valid_urls:
                console.print(f"  [{C_YELLOW}]! No images found on the main page[/]")
                return images

            # Setup download dir
            download_dir = Path(f"downloads/{self.target}/images")
            download_dir.mkdir(parents=True, exist_ok=True)
            
            table = Table(title=f"[{C_CYAN}]Extracted Images[/]", border_style=C_DIM, box=box.SIMPLE)
            table.add_column("Filename", style=C_WHITE)
            table.add_column("Size", style=C_YELLOW)
            table.add_column("URL", style=C_BLUE)

            def download_image(url):
                try:
                    filename = url.split('/')[-1].split('?')[0]
                    if not filename:
                        filename = "image_" + str(hash(url))[:8] + ".jpg"
                    
                    r = self.session.get(url, stream=True, timeout=10)
                    if r.status_code == 200:
                        size_bytes = int(r.headers.get('content-length', 0))
                        size_kb = f"{size_bytes / 1024:.1f} KB" if size_bytes else "Unknown"
                        
                        save_path = download_dir / filename
                        with open(save_path, 'wb') as f:
                            for chunk in r.iter_content(1024):
                                f.write(chunk)
                                
                        return {"url": url, "filename": filename, "size": size_kb, "success": True}
                except:
                    pass
                return {"url": url, "filename": "Failed", "size": "N/A", "success": False}

            console.print(f"  [{C_CYAN}]* Found {len(valid_urls)} images, downloading...[/]")
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TaskProgressColumn(),
                console=console
            ) as progress:
                task = progress.add_task("[cyan]Downloading images...", total=len(valid_urls))
                
                with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
                    futures = {executor.submit(download_image, url): url for url in valid_urls}
                    for future in concurrent.futures.as_completed(futures):
                        result = future.result()
                        if result["success"]:
                            images.append(result)
                            table.add_row(result["filename"], result["size"], result["url"])
                        progress.advance(task)

            if images:
                console.print(table)
                console.print(f"  [{C_GREEN}]✓ Saved {len(images)} images to {download_dir}[/]")
            else:
                console.print(f"  [{C_YELLOW}]! Found images but failed to download them[/]")

        except Exception as e:
            console.print(f"  [{C_RED}]✗ Image extraction error: {e}[/]")

        self.results["images"] = images
        return images

    # ──────────────────────────────────────
    #  MODULE 18: ADMIN PANEL FINDER
    # ──────────────────────────────────────
    def scan_admin_panels(self):
        """Brute-force common admin panel paths."""
        console.print(f"\n[{C_CYAN}][MODULE 18][/] [{C_WHITE}]Admin Panel Finder[/]")
        admin_panels = []
        
        paths = [
            "admin", "administrator", "login", "wp-admin", "wp-login.php", "admin.php", 
            "admin/login", "admin/dashboard", "admin/index.php", "cpanel", "phpmyadmin", 
            "adminer", "controlpanel", "adminpanel", "manage", "manager", "user/login", 
            "panel", "portal", "dashboard", "console", "administrator/login", "admin/cp", 
            "siteadmin", "webadmin", "useradmin", "admin_area", "admin1", "admin2", 
            "adminarea", "admin_login", "site-admin", "myadmin", "admin-login", 
            "moderator", "webmaster", "controlpanel", "admin-console", "cms", "cms/login", 
            "cms/admin", "backend", "backend/login", "system", "system/admin", "maintenance", 
            "_admin", "super", "superadmin", "admin.html", "admin.aspx", "admin.jsp", 
            "administracion", "adm", "adm.php", "member/login", "staff", "staff/login", "secret", "root"
        ]

        def check_path(path):
            url = f"http://{self.target}/{path}"
            try:
                res = self.session.get(url, timeout=5, allow_redirects=False)
                if res.status_code in [200, 301, 302, 401, 403]:
                    return {"path": path, "url": url, "status": res.status_code}
            except:
                pass
            return None

        console.print(f"  [{C_DIM}]Testing {len(paths)} common admin paths...[/]")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.config["threads"]) as executor:
            futures = [executor.submit(check_path, path) for path in paths]
            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                if result:
                    admin_panels.append(result)

        if admin_panels:
            table = Table(title=f"[{C_CYAN}]Discovered Admin Panels[/]", border_style=C_DIM, box=box.SIMPLE)
            table.add_column("Status", style=C_YELLOW)
            table.add_column("Path", style=C_WHITE)
            table.add_column("URL", style=C_BLUE)

            for panel in sorted(admin_panels, key=lambda x: x["status"]):
                status_color = C_GREEN if panel["status"] == 200 else C_YELLOW if panel["status"] in [301, 302] else C_RED
                table.add_row(f"[{status_color}]{panel['status']}[/]", f"/{panel['path']}", panel['url'])
                
                if panel["status"] == 200:
                    self.positives.append(f"Admin panel accessible: {panel['url']}")
                    self.issues.append(f"Exposed admin interface at /{panel['path']}")

            console.print(table)
        else:
            console.print(f"  [{C_GREEN}]✓ No obvious admin panels exposed[/]")

        self.results["admin_panels"] = admin_panels
        return admin_panels

    # ──────────────────────────────────────
    #  MODULE 19: GOOGLE DORKING
    # ──────────────────────────────────────
    def scan_dorks(self):
        """Generate advanced search dorks for the target."""
        console.print(f"\n[{C_CYAN}][MODULE 19][/] [{C_WHITE}]Dork Generator[/]")
        
        dorks = [
            {"category": "Exposed Logins", "query": f"site:{self.target} intitle:\"login\""},
            {"category": "Admin Portals", "query": f"site:{self.target} intitle:\"admin\""},
            {"category": "Admin URLs", "query": f"site:{self.target} inurl:admin"},
            {"category": "Dashboard", "query": f"site:{self.target} intitle:\"dashboard\""},
            {"category": "Database Dumps", "query": f"site:{self.target} filetype:sql"},
            {"category": "Env Variables", "query": f"site:{self.target} filetype:env"},
            {"category": "Log Files", "query": f"site:{self.target} filetype:log"},
            {"category": "Backups", "query": f"site:{self.target} filetype:bak"},
            {"category": "Config Files", "query": f"site:{self.target} filetype:conf"},
            {"category": "PDF Documents", "query": f"site:{self.target} filetype:pdf"},
            {"category": "PHP Info", "query": f"site:{self.target} ext:php intitle:phpinfo"},
            {"category": "WP Content", "query": f"site:{self.target} inurl:wp-content"},
            {"category": "Directory Listing", "query": f"site:{self.target} intext:\"index of /\""},
            {"category": "API Endpoints", "query": f"site:{self.target} inurl:api"},
            {"category": "Error Messages", "query": f"site:{self.target} intitle:\"error\" | intitle:\"exception\""},
            {"category": "Passwords", "query": f"inurl:{self.target} password"},
            {"category": "Shodan Host", "query": f"hostname:{self.target}", "engine": "shodan"},
            {"category": "GitHub Secrets", "query": f"\"{self.target}\" password", "engine": "github"},
        ]

        table = Table(title=f"[{C_CYAN}]Search Dorks[/]", border_style=C_DIM, box=box.SIMPLE)
        table.add_column("Category", style=C_WHITE)
        table.add_column("Query", style=C_YELLOW)
        table.add_column("Link", style=C_BLUE)

        for dork in dorks:
            query_encoded = urllib.parse.quote(dork["query"])
            if dork.get("engine") == "shodan":
                url = f"https://www.shodan.io/search?query={query_encoded}"
            elif dork.get("engine") == "github":
                url = f"https://github.com/search?q={query_encoded}&type=code"
            else:
                url = f"https://www.google.com/search?q={query_encoded}"
            
            dork["url"] = url
            table.add_row(dork["category"], dork["query"], f"[link={url}]Click to Search[/link]")

        console.print(table)
        console.print(f"  [{C_DIM}]* Use these links to find exposed sensitive data manually[/]")
        
        self.results["dorks"] = dorks
        return dorks

    # ──────────────────────────────────────
    #  MODULE 20: SPEED & PERFORMANCE
    # ──────────────────────────────────────
    def scan_speed(self):
        """Measure site speed, TTFB, and performance metrics."""
        console.print(f"\n[{C_CYAN}][MODULE 20][/] [{C_WHITE}]Speed & Performance[/]")
        metrics = {}
        
        try:
            url = f"http://{self.target}"
            times = []
            sizes = []
            ttfb_times = []
            
            # Make 3 requests to get average
            console.print(f"  [{C_DIM}]Measuring response times (3 samples)...[/]")
            for i in range(3):
                start_time = time.time()
                res = self.session.get(url, timeout=10)
                ttfb = res.elapsed.total_seconds()
                end_time = time.time()
                
                times.append(end_time - start_time)
                ttfb_times.append(ttfb)
                sizes.append(len(res.content))
            
            avg_time = sum(times) / len(times)
            avg_ttfb = sum(ttfb_times) / len(ttfb_times)
            avg_size = sum(sizes) / len(sizes)
            
            # Rate performance
            if avg_time < 1.0: rating = f"[{C_GREEN}]Excellent[/]"
            elif avg_time < 3.0: rating = f"[{C_YELLOW}]Good[/]"
            elif avg_time < 5.0: rating = f"[{C_PURPLE}]Average[/]"
            else: rating = f"[{C_RED}]Slow[/]"
            
            metrics = {
                "avg_response_time": round(avg_time, 2),
                "avg_ttfb": round(avg_ttfb, 2),
                "page_size_kb": round(avg_size / 1024, 2),
                "compression": res.headers.get("Content-Encoding", "None"),
                "http_version": "HTTP/2" if getattr(res.raw, "version", 0) == 20 else "HTTP/1.1",
                "redirects": len(res.history)
            }
            
            table = Table(title=f"[{C_CYAN}]Performance Metrics[/]", border_style=C_DIM, box=box.SIMPLE)
            table.add_column("Metric", style=C_WHITE)
            table.add_column("Value", style=C_YELLOW)
            
            table.add_row("Avg Load Time", f"{metrics['avg_response_time']}s ({rating})")
            table.add_row("TTFB", f"{metrics['avg_ttfb']}s")
            table.add_row("Page Size", f"{metrics['page_size_kb']} KB")
            table.add_row("Compression", metrics['compression'])
            table.add_row("Protocol", metrics['http_version'])
            table.add_row("Redirects", str(metrics['redirects']))
            
            console.print(table)
            
        except Exception as e:
            console.print(f"  [{C_RED}]✗ Performance scan failed: {e}[/]")

        self.results["performance"] = metrics
        return metrics

    # ──────────────────────────────────────
    #  MODULE 21: SEO GRABBER
    # ──────────────────────────────────────
    def scan_seo(self):
        """Extract SEO metadata and calculate SEO score."""
        console.print(f"\n[{C_CYAN}][MODULE 21][/] [{C_WHITE}]SEO Grabber[/]")
        seo_data = {}
        score = 0
        
        try:
            res = safe_request(self.session, f"http://{self.target}", timeout=self.config["timeout"])
            if not res or res.status_code != 200:
                console.print(f"  [{C_RED}]✗ Could not fetch page for SEO analysis[/]")
                return seo_data

            html = res.text
            
            # Extract basic tags
            title_match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE | re.DOTALL)
            desc_match = re.search(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']', html, re.IGNORECASE)
            key_match = re.search(r'<meta\s+name=["\']keywords["\']\s+content=["\'](.*?)["\']', html, re.IGNORECASE)
            robots_match = re.search(r'<meta\s+name=["\']robots["\']\s+content=["\'](.*?)["\']', html, re.IGNORECASE)
            viewport_match = re.search(r'<meta\s+name=["\']viewport["\']\s+content=["\'](.*?)["\']', html, re.IGNORECASE)
            canon_match = re.search(r'<link\s+rel=["\']canonical["\']\s+href=["\'](.*?)["\']', html, re.IGNORECASE)
            lang_match = re.search(r'<html[^>]+lang=["\'](.*?)["\']', html, re.IGNORECASE)
            
            # Extract Open Graph tags
            og_tags = re.findall(r'<meta\s+property=["\']og:(.*?)["\']\s+content=["\'](.*?)["\']', html, re.IGNORECASE)
            twitter_tags = re.findall(r'<meta\s+name=["\']twitter:(.*?)["\']\s+content=["\'](.*?)["\']', html, re.IGNORECASE)
            
            # Count headings
            headings = {f"h{i}": len(re.findall(f'<h{i}[^>]*>', html, re.IGNORECASE)) for i in range(1, 7)}
            
            # Has JSON-LD structured data?
            has_schema = "application/ld+json" in html
            
            # Populate data
            seo_data = {
                "title": title_match.group(1).strip() if title_match else None,
                "description": desc_match.group(1).strip() if desc_match else None,
                "keywords": key_match.group(1).strip() if key_match else None,
                "robots": robots_match.group(1).strip() if robots_match else None,
                "viewport": viewport_match.group(1).strip() if viewport_match else None,
                "canonical": canon_match.group(1).strip() if canon_match else None,
                "language": lang_match.group(1).strip() if lang_match else None,
                "og_tags": {k: v for k, v in og_tags},
                "twitter_tags": {k: v for k, v in twitter_tags},
                "headings": headings,
                "structured_data": has_schema
            }
            
            # Calculate score
            if seo_data["title"]: score += 15
            if seo_data["description"]: score += 15
            if seo_data["og_tags"]: score += 10
            if seo_data["canonical"]: score += 10
            if headings["h1"] == 1: score += 10
            if seo_data["viewport"]: score += 10
            if has_schema: score += 10
            if seo_data["keywords"]: score += 5
            if seo_data["robots"]: score += 5
            
            # Assume 10 points for general structure/favicon if we got this far
            score += 10
            seo_data["score"] = min(score, 100)
            
            # Display
            table = Table(title=f"[{C_CYAN}]SEO Analysis (Score: {seo_data['score']}/100)[/]", border_style=C_DIM, box=box.SIMPLE)
            table.add_column("Element", style=C_WHITE)
            table.add_column("Status/Value", style=C_YELLOW)
            
            def status(val): return f"[{C_GREEN}]✓ Found[/]" if val else f"[{C_RED}]✗ Missing[/]"
            
            table.add_row("Title", f"{seo_data['title'][:50]}..." if seo_data['title'] else status(False))
            table.add_row("Description", f"{seo_data['description'][:50]}..." if seo_data['description'] else status(False))
            table.add_row("Canonical", status(seo_data['canonical']))
            table.add_row("Viewport", status(seo_data['viewport']))
            table.add_row("Open Graph", f"{len(seo_data['og_tags'])} tags found" if seo_data['og_tags'] else status(False))
            table.add_row("H1 Tags", f"{headings['h1']} found" + (" (Warning: >1)" if headings['h1'] > 1 else ""))
            table.add_row("Schema.org", status(seo_data['structured_data']))
            
            console.print(table)
            
        except Exception as e:
            console.print(f"  [{C_RED}]✗ SEO scan failed: {e}[/]")

        self.results["seo"] = seo_data
        return seo_data

    # ──────────────────────────────────────
    #  MODULE 22: CONTACT INFO
    # ──────────────────────────────────────
    def scan_contact(self):
        """Extract phones, addresses, and social links."""
        console.print(f"\n[{C_CYAN}][MODULE 22][/] [{C_WHITE}]Contact Extractor[/]")
        contact_data = {"phones": set(), "social": set(), "emails": set()}
        
        pages_to_check = ["", "/contact", "/about", "/contact-us", "/about-us"]
        
        console.print(f"  [{C_DIM}]Crawling pages for contact info...[/]")
        
        for page in pages_to_check:
            try:
                res = self.session.get(f"http://{self.target}{page}", timeout=5)
                if res.status_code == 200:
                    html = res.text
                    
                    # Phones (International & US formats)
                    phones = re.findall(r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', html)
                    # Filter out fake matches
                    for p in phones:
                        clean_p = re.sub(r'[^\d]', '', p)
                        if 10 <= len(clean_p) <= 15 and not clean_p.startswith('000'):
                            contact_data["phones"].add(p.strip())
                            
                    # Social Media
                    social_domains = ['facebook.com', 'twitter.com', 'x.com', 'instagram.com', 
                                     'linkedin.com', 'youtube.com', 'github.com', 'tiktok.com']
                    links = re.findall(r'href=["\'](http[^"\']+)["\']', html, re.IGNORECASE)
                    for link in links:
                        if any(domain in link.lower() for domain in social_domains):
                            contact_data["social"].add(link)
                            
                    # Emails
                    emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html)
                    for e in emails:
                        if not any(ext in e.lower() for ext in ['.png', '.jpg', '.gif', 'sentry.io']):
                            contact_data["emails"].add(e)
                            
            except:
                continue
                
        # Convert sets to lists for JSON serialization
        contact_data = {k: list(v) for k, v in contact_data.items()}
        
        if any(contact_data.values()):
            table = Table(title=f"[{C_CYAN}]Extracted Contact Info[/]", border_style=C_DIM, box=box.SIMPLE)
            table.add_column("Type", style=C_WHITE)
            table.add_column("Value", style=C_YELLOW)
            
            for phone in contact_data["phones"]:
                table.add_row("Phone", phone)
            for email in contact_data["emails"]:
                table.add_row("Email", email)
            for social in contact_data["social"]:
                table.add_row("Social", social)
                
            console.print(table)
        else:
            console.print(f"  [{C_YELLOW}]! No contact information found[/]")
            
        self.results["contact"] = contact_data
        return contact_data

    # ──────────────────────────────────────
    #  MODULE 23: HOSTING & INFRASTRUCTURE
    # ──────────────────────────────────────
    def scan_hosting(self):
        """Identify hosting provider, CDN, and backend infrastructure."""
        console.print(f"\n[{C_CYAN}][MODULE 23][/] [{C_WHITE}]Hosting & Infrastructure[/]")
        infra = {}
        
        # Pull data from other modules
        ip_data = self.results.get("ip_intel", {})
        headers = self.results.get("headers", {}).get("raw", {})
        dns_data = self.results.get("dns", {})
        
        provider = ip_data.get("isp", "Unknown")
        asn = ip_data.get("asn", "")
        
        # ASN to Provider mapping
        asn_map = {
            "AS13335": "Cloudflare", "AS16509": "AWS", "AS8075": "Microsoft Azure", 
            "AS15169": "Google Cloud", "AS14618": "AWS", "AS20940": "Akamai", 
            "AS54113": "Fastly", "AS63949": "Linode", "AS14061": "DigitalOcean", 
            "AS16276": "OVH", "AS24940": "Hetzner", "AS46606": "Bluehost", 
            "AS47846": "GoDaddy"
        }
        
        asn_code = asn.split(' ')[0] if asn else ""
        if asn_code in asn_map:
            provider = asn_map[asn_code]
            
        # CDN Detection
        cdn = "None Detected"
        server_header = str(headers.get("Server", "")).lower()
        if "cloudflare" in server_header: cdn = "Cloudflare"
        elif "akamai" in server_header: cdn = "Akamai"
        elif "cloudfront" in str(headers.get("X-Cache", "")).lower(): cdn = "AWS CloudFront"
        elif "fastly" in str(headers.get("X-Fastly-Request-ID", "")).lower(): cdn = "Fastly"
        elif asn_code == "AS13335": cdn = "Cloudflare (Network Level)"
        
        # Name Servers
        ns_records = dns_data.get("NS", [])
        ns_provider = "Unknown"
        if ns_records:
            ns_str = " ".join(ns_records).lower()
            if "awsdns" in ns_str: ns_provider = "AWS Route53"
            elif "cloudflare" in ns_str: ns_provider = "Cloudflare"
            elif "domaincontrol" in ns_str: ns_provider = "GoDaddy"
            elif "namecheap" in ns_str: ns_provider = "Namecheap"
            else: ns_provider = ns_records[0]
            
        infra = {
            "hosting_provider": provider,
            "asn": asn,
            "cdn": cdn,
            "server": headers.get("Server", "Hidden"),
            "powered_by": headers.get("X-Powered-By", "Hidden"),
            "dns_provider": ns_provider,
            "location": f"{ip_data.get('city', '')}, {ip_data.get('country', '')}".strip(', ')
        }
        
        table = Table(title=f"[{C_CYAN}]Infrastructure Summary[/]", border_style=C_DIM, box=box.SIMPLE)
        table.add_column("Component", style=C_WHITE)
        table.add_column("Details", style=C_YELLOW)
        
        table.add_row("Hosting Provider", infra["hosting_provider"])
        table.add_row("Datacenter / ASN", infra["asn"])
        table.add_row("CDN / WAF", infra["cdn"])
        table.add_row("Web Server", infra["server"])
        table.add_row("DNS Provider", infra["dns_provider"])
        table.add_row("Physical Location", infra["location"])
        
        console.print(table)
        self.results["hosting"] = infra
        return infra

    # ──────────────────────────────────────
    #  MODULE 24: CLONE PROMPT GENERATOR
    # ──────────────────────────────────────
    def generate_clone_prompt(self):
        """Generate an AI prompt to recreate the target site."""
        console.print(f"\n[{C_CYAN}][MODULE 24][/] [{C_WHITE}]Clone Prompt Generator[/]")
        
        tech = ", ".join(self.results.get("technologies", ["HTML", "CSS", "JS"]))
        seo = self.results.get("seo", {})
        title = seo.get("title", self.target)
        desc = seo.get("description", "A website")
        server = self.results.get("hosting", {}).get("server", "standard web server")
        
        prompt = f"""Act as an expert Full-Stack Developer and UI/UX Designer.
I need you to recreate the website '{self.target}'.

TECHNICAL SPECIFICATIONS:
- Tech Stack: {tech}
- Page Title: "{title}"
- SEO Description: "{desc}"
- Deployment Environment: Optimize for {server}

REQUIREMENTS:
1. Recreate the core structure and layout of the main page using modern, responsive CSS (Flexbox/Grid).
2. Implement similar typography, color schemes, and visual hierarchy.
3. Write clean, semantic HTML5 structure matching the original's SEO flow.
4. Include necessary JavaScript for interactive components (navbars, modals, sliders).
5. Ensure the code is production-ready, mobile-responsive, and properly commented.

Please provide the complete source code (HTML, CSS, JS) organized logically.
"""
        
        panel = Panel(
            prompt.strip(),
            title=f"[{C_CYAN}]AI Clone Prompt[/]",
            border_style=C_DIM,
            padding=(1, 2)
        )
        console.print(panel)
        console.print(f"  [{C_DIM}]* Copy this prompt into ChatGPT, Claude, or Gemini to recreate the site structure[/]")
        
        self.results["clone_prompt"] = prompt.strip()
        return prompt.strip()

    # ──────────────────────────────────────
    #  RISK ASSESSMENT (Aggregator)
    # ──────────────────────────────────────
    def calculate_risk(self):

        """Calculate overall risk score from all modules."""
        console.print(f"\n[{C_CYAN}][ASSESSMENT][/] [{C_WHITE}]Risk Score Calculation[/]")

        score = 100
        for issue in self.issues:
            if any(word in issue.lower() for word in ["expired", "high", "critical", "risky port"]):
                score -= 10
            elif any(word in issue.lower() for word in ["missing", "failed", "no spf", "no dmarc", "waf"]):
                score -= 5
            else:
                score -= 3

        score = max(0, min(100, score))

        if score >= 80:
            level, color = "LOW RISK", C_GREEN
        elif score >= 60:
            level, color = "MODERATE", C_YELLOW
        elif score >= 40:
            level, color = "ELEVATED", "bright_red"
        else:
            level, color = "HIGH RISK", C_RED

        # Score display
        bar_filled = int(score / 5)
        bar = f"[{color}]{'█' * bar_filled}[/][{C_DIM}]{'░' * (20 - bar_filled)}[/]"

        score_panel = (
            f"\n  [{color}]{'━' * 20}[/]\n"
            f"  [{color}]   SCORE: {score}/100[/]\n"
            f"  [{color}]   {level}[/]\n"
            f"  [{color}]{'━' * 20}[/]\n\n"
            f"  {bar}\n"
        )
        console.print(score_panel)

        # Issues
        if self.issues:
            console.print(f"  [{C_RED}]Issues ({len(self.issues)}):[/]")
            for i in self.issues:
                console.print(f"    [{C_RED}]⚠[/] {i}")

        if self.positives:
            console.print(f"\n  [{C_GREEN}]Positives ({len(self.positives)}):[/]")
            for p in self.positives:
                console.print(f"    [{C_GREEN}]✓[/] {p}")

        self.results["risk_score"] = {
            "score": score,
            "level": level,
            "issues": self.issues,
            "positives": self.positives,
        }
        return score

    # ──────────────────────────────────────
    #  SCAN PROFILES
    # ──────────────────────────────────────
    def run_quick(self):
        """Quick scan — essential modules only."""
        self.scan_ip_intel()
        self.scan_dns()
        self.scan_ssl()
        self.scan_headers()
        self.calculate_risk()

    def run_full(self):
        """Full scan — all modules."""
        self.scan_ip_intel()
        self.scan_whois()
        self.scan_dns()
        self.scan_reverse_dns()
        self.scan_subdomains()
        self.scan_ports()
        self.scan_ssl()
        self.scan_headers()
        self.scan_waf()
        self.scan_tech()
        self.scan_http_methods()
        self.scan_directories()
        self.scan_robots()
        self.scan_emails()
        self.scan_cookies()
        self.scan_links()
        self.scan_images()
        self.scan_admin_panels()
        self.scan_dorks()
        self.scan_speed()
        self.scan_seo()
        self.scan_contact()
        self.scan_hosting()
        self.generate_clone_prompt()
        self.calculate_risk()

    def run_web_analysis(self):
        """Web-focused analysis."""
        self.scan_ssl()
        self.scan_headers()
        self.scan_waf()
        self.scan_tech()
        self.scan_http_methods()
        self.scan_directories()
        self.scan_robots()
        self.scan_cookies()
        self.calculate_risk()

    def run_osint(self):
        """OSINT harvest."""
        self.scan_ip_intel()
        self.scan_whois()
        self.scan_dns()
        self.scan_subdomains()
        self.scan_emails()
        self.scan_links()
        self.calculate_risk()

    def run_network(self):
        """Network-focused scan."""
        self.scan_ip_intel()
        self.scan_dns()
        self.scan_reverse_dns()
        self.scan_ports()
        self.scan_ssl()
        self.calculate_risk()

    def run_custom(self, modules):
        """Run selected modules."""
        module_map = {
            "ip": self.scan_ip_intel,
            "whois": self.scan_whois,
            "dns": self.scan_dns,
            "rdns": self.scan_reverse_dns,
            "subdomains": self.scan_subdomains,
            "ports": self.scan_ports,
            "ssl": self.scan_ssl,
            "headers": self.scan_headers,
            "waf": self.scan_waf,
            "tech": self.scan_tech,
            "methods": self.scan_http_methods,
            "dirs": self.scan_directories,
            "robots": self.scan_robots,
            "emails": self.scan_emails,
            "cookies": self.scan_cookies,
            "links": self.scan_links,
            "images": self.scan_images,
            "admin": self.scan_admin_panels,
            "dorks": self.scan_dorks,
            "speed": self.scan_speed,
            "seo": self.scan_seo,
            "contact": self.scan_contact,
            "hosting": self.scan_hosting,
            "clone": self.generate_clone_prompt,
        }
        for mod in modules:
            mod = mod.strip().lower()
            if mod in module_map:
                module_map[mod]()
        self.calculate_risk()

    def finalize(self):
        """Finalize scan and display summary."""
        self.scan_time = time.time() - self.start_time
        console.print(Rule(style=C_CYAN))
        console.print(f"\n[{C_CYAN}]⬡ Scan Complete[/] — [{C_WHITE}]{self.target}[/] — [{C_GREEN}]{format_duration(self.scan_time)}[/]\n")


# ═══════════════════════════════════════════════════════════════
#  SECTION 6: REPORT GENERATION
# ═══════════════════════════════════════════════════════════════

def save_json_report(engine, output_path):
    """Save results as JSON."""
    report = {
        "tool": f"{TOOL_NAME} v{TOOL_VERSION} {TOOL_CODENAME}",
        "author": __author__,
        "github": __github__,
        "target": engine.target,
        "ip": engine.ip,
        "timestamp": datetime.now().isoformat(),
        "scan_duration": format_duration(engine.scan_time),
        "results": {},
    }

    # Serialize results (handle non-serializable types)
    for key, val in engine.results.items():
        try:
            json.dumps(val)
            report["results"][key] = val
        except (TypeError, ValueError):
            report["results"][key] = str(val)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)

    console.print(f"  [{C_GREEN}]✓ JSON report saved:[/] [{C_CYAN}]{output_path}[/]")

def save_html_report(engine, output_path):
    """Save results as a beautiful HTML report."""
    score_data = engine.results.get("risk_score", {})
    score = score_data.get("score", "N/A")
    level = score_data.get("level", "N/A")
    issues = score_data.get("issues", [])
    positives = score_data.get("positives", [])

    issues_html = "".join(f"<li class='issue'>⚠ {i}</li>" for i in issues)
    positives_html = "".join(f"<li class='positive'>✓ {p}</li>" for p in positives)

    modules_html = ""
    for mod_name, mod_data in engine.results.items():
        if mod_name == "risk_score":
            continue
        try:
            data_str = json.dumps(mod_data, indent=2, default=str)
        except Exception:
            data_str = str(mod_data)
        modules_html += f"""
        <div class="module-card">
            <h3>{mod_name.upper().replace('_', ' ')}</h3>
            <pre>{data_str}</pre>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CK-RECON Report — {engine.target}</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#0a0e18;color:#c9d6e8;font-family:'Segoe UI',sans-serif;padding:30px}}
.container{{max-width:1000px;margin:0 auto}}
h1{{color:#00f0ff;font-size:28px;margin-bottom:5px}}
h2{{color:#a855f7;font-size:18px;margin:25px 0 10px}}
h3{{color:#00f0ff;font-size:14px;letter-spacing:1px;margin-bottom:8px}}
.meta{{color:#5a6a8a;font-size:13px;margin-bottom:30px}}
.score-box{{text-align:center;padding:30px;background:rgba(0,240,255,0.05);border:1px solid rgba(0,240,255,0.15);border-radius:12px;margin:20px 0}}
.score-number{{font-size:64px;font-weight:700;color:{"#22c55e" if score != "N/A" and score >= 70 else "#ff9f43" if score != "N/A" and score >= 40 else "#ff3366"}}}
.score-label{{font-size:16px;letter-spacing:3px;margin-top:5px;color:{"#22c55e" if score != "N/A" and score >= 70 else "#ff9f43" if score != "N/A" and score >= 40 else "#ff3366"}}}
.module-card{{background:rgba(8,15,32,0.7);border:1px solid rgba(0,240,255,0.08);border-radius:10px;padding:16px;margin:12px 0}}
.module-card pre{{font-size:12px;color:#7a8baa;overflow-x:auto;white-space:pre-wrap;word-break:break-all;margin-top:8px}}
ul{{list-style:none;padding:0}}
li{{padding:4px 0;font-size:13px}}
.issue{{color:#ff3366}}
.positive{{color:#22c55e}}
.footer{{text-align:center;color:#3d4f6f;font-size:12px;margin-top:40px;padding-top:20px;border-top:1px solid rgba(255,255,255,0.05)}}
.footer a{{color:#00f0ff}}
</style>
</head>
<body>
<div class="container">
<h1>⬡ CK-RECON Report</h1>
<p class="meta">Target: <strong style="color:#00f0ff">{engine.target}</strong> | IP: {engine.ip} | Scanned: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Duration: {format_duration(engine.scan_time)}</p>

<div class="score-box">
<div class="score-number">{score}</div>
<div class="score-label">{level}</div>
</div>

<h2>⚠ Issues ({len(issues)})</h2>
<ul>{issues_html}</ul>

<h2>✓ Positives ({len(positives)})</h2>
<ul>{positives_html}</ul>

<h2>📋 Module Results</h2>
{modules_html}

<div class="footer">
Generated by <a href="{__github__}">{TOOL_NAME} v{TOOL_VERSION}</a> | {__author__} | <a href="{__website__}">{__website__}</a>
</div>
</div>
</body>
</html>"""

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    console.print(f"  [{C_GREEN}]✓ HTML report saved:[/] [{C_CYAN}]{output_path}[/]")

def save_txt_report(engine, output_path):
    """Save results as plain text."""
    lines = []
    lines.append("=" * 60)
    lines.append(f"  CK-RECON v{TOOL_VERSION} {TOOL_CODENAME} — Scan Report")
    lines.append(f"  Author: {__author__}")
    lines.append("=" * 60)
    lines.append("")
    lines.append(f"Target    : {engine.target}")
    lines.append(f"IP        : {engine.ip}")
    lines.append(f"Timestamp : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"Duration  : {format_duration(engine.scan_time)}")
    lines.append("")

    score_data = engine.results.get("risk_score", {})
    lines.append(f"RISK SCORE: {score_data.get('score', 'N/A')}/100 ({score_data.get('level', 'N/A')})")
    lines.append("")

    for mod_name, mod_data in engine.results.items():
        if mod_name == "risk_score": continue
        lines.append(f"\n[{mod_name.upper().replace('_', ' ')}]")
        try:
            if isinstance(mod_data, dict):
                for k, v in mod_data.items(): lines.append(f"  {k}: {v}")
            elif isinstance(mod_data, list):
                for item in mod_data[:30]: lines.append(f"  - {item}")
            else:
                lines.append(f"  {mod_data}")
        except:
            lines.append(f"  {str(mod_data)[:200]}")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    console.print(f"  [{C_GREEN}]✓ TXT report saved:[/] [{C_CYAN}]{output_path}[/]")

def save_csv_report(engine, output_path):
    """Save results as CSV spreadsheet."""
    import csv
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Category", "Key", "Value"])
        writer.writerow(["Target", "Domain", engine.target])
        writer.writerow(["Target", "IP", engine.ip])
        
        for mod_name, mod_data in engine.results.items():
            mod_label = mod_name.upper()
            try:
                if isinstance(mod_data, dict):
                    for k, v in mod_data.items(): writer.writerow([mod_label, str(k), str(v)[:500]])
                elif isinstance(mod_data, list):
                    for i, item in enumerate(mod_data[:50]): writer.writerow([mod_label, f"Item {i+1}", str(item)[:500]])
                else:
                    writer.writerow([mod_label, "Data", str(mod_data)[:500]])
            except:
                pass
    console.print(f"  [{C_GREEN}]✓ CSV report saved:[/] [{C_CYAN}]{output_path}[/]")

def save_pdf_report(engine, output_path):
    """Save results as PDF report."""
    try:
        from fpdf import FPDF
    except ImportError:
        console.print(f"  [{C_YELLOW}]⚡ PDF export requires fpdf2: pip install fpdf2[/]")
        return
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, f"CK-RECON Scan Report - {engine.target}", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "", 10)
    
    score_data = engine.results.get("risk_score", {})
    pdf.cell(0, 10, f"Risk Score: {score_data.get('score', 'N/A')}/100", new_x="LMARGIN", new_y="NEXT")
    
    for mod_name, mod_data in engine.results.items():
        if mod_name == "risk_score": continue
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 10, mod_name.upper(), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        try:
            if isinstance(mod_data, dict):
                for k, v in mod_data.items():
                    text = f"{k}: {v}".encode('latin-1', 'replace').decode('latin-1')
                    pdf.multi_cell(0, 5, f"  {text[:120]}")
            elif isinstance(mod_data, list):
                for item in mod_data[:20]:
                    text = str(item).encode('latin-1', 'replace').decode('latin-1')
                    pdf.multi_cell(0, 5, f"  - {text[:120]}")
        except:
            pass
            
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    pdf.output(output_path)
    console.print(f"  [{C_GREEN}]✓ PDF report saved:[/] [{C_CYAN}]{output_path}[/]")

def show_intelligence_tips(engine):
    """Built-in intelligence recommendations."""
    console.print(f"\n[{C_CYAN}]🧠 CK-INTEL — Smart Analysis[/]\n")
    tips = []
    
    score = engine.results.get("risk_score", {}).get("score", 100)
    if score < 50: tips.append(("CRITICAL", "Target has significant security issues.", C_RED))
    
    ports = engine.results.get("ports", [])
    if any(isinstance(p, dict) and p.get("port") in (21, 23, 3389) for p in ports):
        tips.append(("HIGH", "Dangerous ports open (FTP, Telnet, RDP).", C_RED))
        
    ssl = engine.results.get("ssl", {})
    if ssl and not ssl.get("valid"):
        tips.append(("HIGH", "SSL certificate is invalid.", C_RED))
        
    admin = engine.results.get("admin_panels", [])
    if any(isinstance(a, dict) and a.get("status") == 200 for a in admin):
        tips.append(("HIGH", "Publicly accessible admin panels found!", C_RED))
        
    if not tips: tips.append(("OK", "Target looks well-configured.", C_GREEN))
    
    for severity, tip, color in tips: console.print(f"  [{color}][{severity}][/] {tip}")
    console.print()


def save_txt_report(engine, output_path):
    """Save results as plain text."""
    lines = []
    lines.append("=" * 60)
    lines.append(f"  CK-RECON v{TOOL_VERSION} {TOOL_CODENAME} — Scan Report")
    lines.append(f"  Author: {__author__}")
    lines.append(f"  GitHub: {__github__}")
    lines.append("=" * 60)
    lines.append(f"")
    lines.append(f"Target    : {engine.target}")
    lines.append(f"IP        : {engine.ip}")
    lines.append(f"Timestamp : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"Duration  : {format_duration(engine.scan_time)}")
    lines.append(f"")

    score_data = engine.results.get("risk_score", {})
    lines.append(f"RISK SCORE: {score_data.get('score', 'N/A')}/100 ({score_data.get('level', 'N/A')})")
    lines.append("")

    issues = score_data.get("issues", [])
    if issues:
        lines.append(f"ISSUES ({len(issues)}):")
        for i in issues:
            lines.append(f"  [!] {i}")
        lines.append("")

    positives = score_data.get("positives", [])
    if positives:
        lines.append(f"POSITIVES ({len(positives)}):")
        for p in positives:
            lines.append(f"  [+] {p}")
        lines.append("")

    lines.append("-" * 60)
    lines.append("MODULE RESULTS")
    lines.append("-" * 60)

    for mod_name, mod_data in engine.results.items():
        if mod_name == "risk_score":
            continue
        lines.append(f"")
        lines.append(f"[{mod_name.upper().replace('_', ' ')}]")
        try:
            if isinstance(mod_data, dict):
                for k, v in mod_data.items():
                    lines.append(f"  {k}: {v}")
            elif isinstance(mod_data, list):
                for item in mod_data[:30]:
                    lines.append(f"  - {item}")
                if len(mod_data) > 30:
                    lines.append(f"  ... and {len(mod_data) - 30} more")
            else:
                lines.append(f"  {mod_data}")
        except Exception:
            lines.append(f"  {str(mod_data)[:200]}")

    lines.append("")
    lines.append("=" * 60)
    lines.append(f"Generated by {TOOL_NAME} v{TOOL_VERSION} | {__author__}")
    lines.append(f"{__github__} | {__website__}")
    lines.append("=" * 60)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    console.print(f"  [{C_GREEN}]✓ TXT report saved:[/] [{C_CYAN}]{output_path}[/]")


def save_csv_report(engine, output_path):
    """Save results as CSV spreadsheet."""
    import csv
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["CK-RECON Report", engine.target, datetime.now().isoformat()])
        writer.writerow([])
        writer.writerow(["Category", "Key", "Value"])

        # Basic info
        writer.writerow(["Target", "Domain", engine.target])
        writer.writerow(["Target", "IP", engine.ip])
        writer.writerow(["Target", "Scan Duration", format_duration(engine.scan_time)])

        # Risk score
        score_data = engine.results.get("risk_score", {})
        writer.writerow(["Risk", "Score", score_data.get("score", "N/A")])
        writer.writerow(["Risk", "Level", score_data.get("level", "N/A")])

        for issue in score_data.get("issues", []):
            writer.writerow(["Issue", "Warning", issue])
        for pos in score_data.get("positives", []):
            writer.writerow(["Positive", "Good", pos])

        # Module results
        for mod_name, mod_data in engine.results.items():
            if mod_name == "risk_score":
                continue
            mod_label = mod_name.upper().replace("_", " ")
            try:
                if isinstance(mod_data, dict):
                    for k, v in mod_data.items():
                        if isinstance(v, (list, dict)):
                            writer.writerow([mod_label, str(k), json.dumps(v, default=str)[:500]])
                        else:
                            writer.writerow([mod_label, str(k), str(v)[:500]])
                elif isinstance(mod_data, list):
                    for i, item in enumerate(mod_data[:50]):
                        if isinstance(item, dict):
                            writer.writerow([mod_label, f"Item {i+1}", json.dumps(item, default=str)[:500]])
                        else:
                            writer.writerow([mod_label, f"Item {i+1}", str(item)[:500]])
                else:
                    writer.writerow([mod_label, "Data", str(mod_data)[:500]])
            except Exception:
                writer.writerow([mod_label, "Data", str(mod_data)[:200]])

        writer.writerow([])
        writer.writerow(["Generated by", f"{TOOL_NAME} v{TOOL_VERSION}", __github__])

    console.print(f"  [{C_GREEN}]✓ CSV report saved:[/] [{C_CYAN}]{output_path}[/]")


def save_pdf_report(engine, output_path):
    """Save results as PDF report."""
    try:
        from fpdf import FPDF
    except ImportError:
        console.print(f"  [{C_YELLOW}]⚡ PDF export requires fpdf2: pip install fpdf2[/]")
        return

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 22)
    pdf.cell(0, 12, "CK-RECON Scan Report", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"v{TOOL_VERSION} {TOOL_CODENAME} | {__author__}", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.cell(0, 6, __github__, new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(8)

    # Target info
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 8, "Target Information", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Target: {engine.target}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"IP: {engine.ip}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Duration: {format_duration(engine.scan_time)}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # Risk Score
    score_data = engine.results.get("risk_score", {})
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 8, f"Risk Score: {score_data.get('score', 'N/A')}/100 ({score_data.get('level', 'N/A')})", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font("Helvetica", "", 9)
    for issue in score_data.get("issues", []):
        pdf.cell(0, 5, f"  [!] {issue}", new_x="LMARGIN", new_y="NEXT")
    for pos in score_data.get("positives", []):
        pdf.cell(0, 5, f"  [+] {pos}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # Module results
    for mod_name, mod_data in engine.results.items():
        if mod_name == "risk_score":
            continue
        pdf.set_font("Helvetica", "B", 12)
        title = mod_name.upper().replace("_", " ")
        pdf.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Courier", "", 8)

        try:
            if isinstance(mod_data, dict):
                for k, v in mod_data.items():
                    text = f"{k}: {v}"
                    text = text.encode('latin-1', errors='replace').decode('latin-1')
                    pdf.multi_cell(0, 4, f"  {text[:120]}")
            elif isinstance(mod_data, list):
                for item in mod_data[:25]:
                    text = str(item)
                    text = text.encode('latin-1', errors='replace').decode('latin-1')
                    pdf.multi_cell(0, 4, f"  - {text[:120]}")
                if len(mod_data) > 25:
                    pdf.cell(0, 4, f"  ... and {len(mod_data) - 25} more", new_x="LMARGIN", new_y="NEXT")
            else:
                text = str(mod_data)[:300]
                text = text.encode('latin-1', errors='replace').decode('latin-1')
                pdf.multi_cell(0, 4, f"  {text}")
        except Exception as e:
            pdf.cell(0, 4, f"  [Data could not be rendered: {str(e)[:50]}]", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # Footer
    pdf.ln(8)
    pdf.set_font("Helvetica", "I", 8)
    pdf.cell(0, 5, f"Generated by {TOOL_NAME} v{TOOL_VERSION} | {__author__} | {__github__}", new_x="LMARGIN", new_y="NEXT", align="C")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    pdf.output(output_path)
    console.print(f"  [{C_GREEN}]✓ PDF report saved:[/] [{C_CYAN}]{output_path}[/]")


# ═══════════════════════════════════════════════════════════════
#  SECTION 7: INTERACTIVE MENU SYSTEM
# ═══════════════════════════════════════════════════════════════

def interactive_menu():
    """Main interactive menu loop."""
    show_banner()
    show_system_info()

    while True:
        menu_table = Table(show_header=False, box=box.ROUNDED, border_style=C_DIM, padding=(0, 2), width=58)
        menu_table.add_column(width=6, justify="center")
        menu_table.add_column()

        menu_table.add_row(f"[{C_CYAN}] 1 [/]", f"[{C_WHITE}]🎯  Quick Recon[/]           [{C_DIM}]IP + DNS + SSL + Headers[/]")
        menu_table.add_row(f"[{C_CYAN}] 2 [/]", f"[{C_WHITE}]🔥  Full Assault[/]          [{C_DIM}]All 16 modules[/]")
        menu_table.add_row(f"[{C_CYAN}] 3 [/]", f"[{C_WHITE}]🔍  Custom Scan[/]           [{C_DIM}]Pick your modules[/]")
        menu_table.add_row(f"[{C_CYAN}] 4 [/]", f"[{C_WHITE}]🔫  Port Scanner[/]          [{C_DIM}]TCP scan + banners[/]")
        menu_table.add_row(f"[{C_CYAN}] 5 [/]", f"[{C_WHITE}]🕸️   Web Analysis[/]          [{C_DIM}]SSL + WAF + Tech + Dirs[/]")
        menu_table.add_row(f"[{C_CYAN}] 6 [/]", f"[{C_WHITE}]📧  OSINT Harvest[/]         [{C_DIM}]Emails + Subdomains + WHOIS[/]")
        menu_table.add_row(f"[{C_CYAN}] 7 [/]", f"[{C_WHITE}]🌐  Network Recon[/]         [{C_DIM}]IP + DNS + Ports + SSL[/]")
        menu_table.add_row("", "")
        menu_table.add_row(f"[{C_CYAN}] 8 [/]", f"[{C_WHITE}]📷  Image & Media[/]         [{C_DIM}]Download images + SEO[/]")
        menu_table.add_row(f"[{C_CYAN}] 9 [/]", f"[{C_WHITE}]🔑  Admin & Dorks[/]         [{C_DIM}]Admin panels + Dorking[/]")
        menu_table.add_row("", "")
        menu_table.add_row(f"[{C_PURPLE}]10 [/]", f"[{C_WHITE}]🌐  Web Dashboard[/]        [{C_DIM}]Launch browser UI[/]")
        menu_table.add_row(f"[{C_YELLOW}]11 [/]", f"[{C_WHITE}]⚙️   Settings[/]             [{C_DIM}]Threads, timeout, proxy[/]")
        menu_table.add_row(f"[{C_BLUE}]12 [/]", f"[{C_WHITE}]📖  About / Author[/]        [{C_DIM}]Credits & info[/]")
        menu_table.add_row(f"[{C_RED}] 0 [/]", f"[{C_WHITE}]🚪  Exit[/]")

        console.print(Align.center(menu_table))
        console.print()

        try:
            choice = Prompt.ask(f"  [{C_CYAN}]ck-recon[/] [{C_DIM}]>[/]", default="0")
        except (KeyboardInterrupt, EOFError):
            show_exit_banner()
            sys.exit(0)

        if choice == "0":
            show_exit_banner()
            sys.exit(0)

        elif choice in ("1", "2", "3", "4", "5", "6", "7", "8", "9"):
            target = Prompt.ask(f"\n  [{C_CYAN}]Enter target[/] [{C_DIM}](domain/IP)[/]")
            if not target:
                continue

            config = {**DEFAULT_CONFIG}

            if choice == "4":
                port_opt = Prompt.ask(f"  [{C_DIM}]Port range[/]", choices=["top100", "top1000", "custom"], default="top100")
                if port_opt == "top1000":
                    config["port_range"] = "top1000"
                elif port_opt == "custom":
                    custom = Prompt.ask(f"  [{C_DIM}]Enter ports (e.g., 80,443,8080)[/]")
                    config["custom_ports"] = [int(p.strip()) for p in custom.split(",") if p.strip().isdigit()]

            engine = ScanEngine(target, config)

            console.print(Rule(f"[{C_CYAN}]Scanning: {engine.target}[/]", style=C_CYAN))
            console.print(f"  [{C_DIM}]Target:[/] [{C_CYAN}]{engine.target}[/] | [{C_DIM}]IP:[/] [{C_GREEN}]{engine.ip or 'Resolving...'}[/]")

            start = time.time()

            if choice == "1":
                engine.run_quick()
            elif choice == "2":
                engine.run_full()
            elif choice == "3":
                custom_scan_menu(engine)
            elif choice == "4":
                engine.scan_ports()
                engine.calculate_risk()
            elif choice == "5":
                engine.run_web_analysis()
            elif choice == "6":
                engine.run_osint()
            elif choice == "7":
                engine.run_network()

            engine.finalize()

            # Show intelligence tips
            show_intelligence_tips(engine)

            # Ask to save report
            if Confirm.ask(f"\n  [{C_CYAN}]Save report?[/]", default=True):
                fmt = Prompt.ask(f"  [{C_DIM}]Format[/]", choices=["json", "html", "txt", "csv", "pdf", "all"], default="all")
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                base_path = f"reports/{engine.target}_{ts}"
                Path("reports").mkdir(exist_ok=True)
                if fmt in ("json", "all"): save_json_report(engine, f"{base_path}.json")
                if fmt in ("html", "all"): save_html_report(engine, f"{base_path}.html")
                if fmt in ("txt", "all"): save_txt_report(engine, f"{base_path}.txt")
                if fmt in ("csv", "all"): save_csv_report(engine, f"{base_path}.csv")
                if fmt in ("pdf", "all"): save_pdf_report(engine, f"{base_path}.pdf")

            Prompt.ask(f"\n  [{C_DIM}]Press Enter to continue...[/]", default="")
            show_banner()
            show_system_info()

        elif choice == "8":
            target = Prompt.ask(f"\n  [{C_CYAN}]Enter target[/] [{C_DIM}](domain/IP)[/]")
            if target:
                engine = ScanEngine(target)
                console.print(Rule(f"[{C_CYAN}]Image & Media: {engine.target}[/]", style=C_CYAN))
                engine.scan_images()
                engine.scan_seo()
                engine.scan_speed()
                engine.scan_contact()
                engine.generate_clone_prompt()
                engine.finalize()
                if Confirm.ask(f"\n  [{C_CYAN}]Save report?[/]", default=True):
                    fmt = Prompt.ask(f"  [{C_DIM}]Format[/]", choices=["json", "html", "txt", "csv", "pdf", "all"], default="all")
                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    base_path = f"reports/{engine.target}_{ts}"
                    Path("reports").mkdir(exist_ok=True)
                    if fmt in ("json", "all"): save_json_report(engine, f"{base_path}.json")
                    if fmt in ("html", "all"): save_html_report(engine, f"{base_path}.html")
                    if fmt in ("txt", "all"): save_txt_report(engine, f"{base_path}.txt")
                    if fmt in ("csv", "all"): save_csv_report(engine, f"{base_path}.csv")
                    if fmt in ("pdf", "all"): save_pdf_report(engine, f"{base_path}.pdf")
            Prompt.ask(f"\n  [{C_DIM}]Press Enter to continue...[/]", default="")
            show_banner()
            show_system_info()

        elif choice == "9":
            target = Prompt.ask(f"\n  [{C_CYAN}]Enter target[/] [{C_DIM}](domain/IP)[/]")
            if target:
                engine = ScanEngine(target)
                console.print(Rule(f"[{C_CYAN}]Admin & Dorks: {engine.target}[/]", style=C_CYAN))
                engine.scan_admin_panels()
                engine.scan_dorks()
                engine.scan_hosting()
                engine.finalize()
                if Confirm.ask(f"\n  [{C_CYAN}]Save report?[/]", default=True):
                    fmt = Prompt.ask(f"  [{C_DIM}]Format[/]", choices=["json", "html", "txt", "csv", "pdf", "all"], default="all")
                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    base_path = f"reports/{engine.target}_{ts}"
                    Path("reports").mkdir(exist_ok=True)
                    if fmt in ("json", "all"): save_json_report(engine, f"{base_path}.json")
                    if fmt in ("html", "all"): save_html_report(engine, f"{base_path}.html")
                    if fmt in ("txt", "all"): save_txt_report(engine, f"{base_path}.txt")
                    if fmt in ("csv", "all"): save_csv_report(engine, f"{base_path}.csv")
                    if fmt in ("pdf", "all"): save_pdf_report(engine, f"{base_path}.pdf")
            Prompt.ask(f"\n  [{C_DIM}]Press Enter to continue...[/]", default="")
            show_banner()
            show_system_info()

        elif choice == "10":
            launch_web_dashboard()
            Prompt.ask(f"\n  [{C_DIM}]Press Enter to continue...[/]", default="")
            show_banner()
            show_system_info()

        elif choice == "11":
            settings_menu()
            show_banner()
            show_system_info()

        elif choice == "12":
            show_about()
            Prompt.ask(f"\n  [{C_DIM}]Press Enter to continue...[/]", default="")
            show_banner()
            show_system_info()

        else:
            console.print(f"  [{C_RED}]Invalid option. Try again.[/]")


def custom_scan_menu(engine):
    """Interactive module selection for custom scan."""
    console.print(f"\n  [{C_CYAN}]Available Modules:[/]\n")

    modules_list = [
        ("ip", "IP Intelligence"),
        ("whois", "WHOIS Lookup"),
        ("dns", "DNS Enumeration"),
        ("rdns", "Reverse DNS"),
        ("subdomains", "Subdomain Discovery"),
        ("ports", "Port Scanner"),
        ("ssl", "SSL/TLS Analysis"),
        ("headers", "Security Headers"),
        ("waf", "WAF Detection"),
        ("tech", "Technology Detection"),
        ("methods", "HTTP Methods"),
        ("dirs", "Directory Scanner"),
        ("robots", "Robots.txt & Sitemap"),
        ("emails", "Email Harvester"),
        ("cookies", "Cookie Analysis"),
        ("links", "Link Extractor"),
        ("images", "Image Extractor"),
        ("admin", "Admin Panel Finder"),
        ("dorks", "Google Dorking"),
        ("speed", "Speed & Performance"),
        ("seo", "SEO Grabber"),
        ("contact", "Contact Info"),
        ("hosting", "Hosting & Infra"),
        ("clone", "Clone Prompt"),
    ]

    table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
    table.add_column(width=4, justify="right")
    table.add_column(width=12)
    table.add_column()

    for i, (key, name) in enumerate(modules_list, 1):
        table.add_row(f"[{C_CYAN}]{i}[/]", f"[{C_DIM}]{key}[/]", f"[{C_WHITE}]{name}[/]")

    console.print(table)
    selection = Prompt.ask(f"\n  [{C_CYAN}]Select modules[/] [{C_DIM}](comma-separated numbers, e.g., 1,3,5,6)[/]")

    selected = []
    for s in selection.split(","):
        s = s.strip()
        if s.isdigit():
            idx = int(s) - 1
            if 0 <= idx < len(modules_list):
                selected.append(modules_list[idx][0])

    if selected:
        console.print(f"  [{C_GREEN}]Running: {', '.join(selected)}[/]")
        engine.run_custom(selected)
    else:
        console.print(f"  [{C_RED}]No valid modules selected[/]")


def settings_menu():
    """Settings configuration menu."""
    config = {**DEFAULT_CONFIG}

    console.print(f"\n  [{C_CYAN}]⚙️ Settings[/]\n")

    table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
    table.add_column("Setting", style=C_DIM, width=20)
    table.add_column("Current Value", style=C_CYAN)

    for key, val in config.items():
        table.add_row(key, str(val))

    console.print(table)
    console.print(f"\n  [{C_DIM}]Settings are applied per-session. Edit DEFAULT_CONFIG in source for persistence.[/]")


def show_about():
    """Display about/author information."""
    console.print()
    about_panel = Panel(
        f"""
  [{C_CYAN}]╔══════════════════════════════════════════════════════╗[/]
  [{C_CYAN}]║[/]                                                      [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_WHITE}]CK-RECON v{TOOL_VERSION} {TOOL_CODENAME}[/]                                [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_DIM}]Advanced OSINT Reconnaissance Framework[/]             [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]                                                      [{C_CYAN}]║[/]
  [{C_CYAN}]╠══════════════════════════════════════════════════════╣[/]
  [{C_CYAN}]║[/]                                                      [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_WHITE}]Author    :[/] [{C_GREEN}]CyberKallan (Arjun T M)[/]              [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_WHITE}]Role      :[/] Cybersecurity Analyst & Pentester     [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_WHITE}]Location  :[/] Kerala, India 🇮🇳                      [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_WHITE}]Award     :[/] [{C_YELLOW}]🏆 India Book Record 2023[/]             [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]                                                      [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_WHITE}]GitHub    :[/] [{C_BLUE}]{__github__}[/]         [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_WHITE}]Website   :[/] [{C_BLUE}]{__website__}[/]                  [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_WHITE}]Instagram :[/] [{C_PURPLE}]{__instagram__}[/]    [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_WHITE}]YouTube   :[/] [{C_RED}]{__youtube__}[/]  [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]                                                      [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_DIM}]OS   : Kali Linux / Parrot OS[/]                      [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_DIM}]Shell: zsh / bash[/]                                   [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_DIM}]Editor: vim / VS Code[/]                               [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]                                                      [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]   [{C_YELLOW}]⭐ Star this repo if you find it useful![/]           [{C_CYAN}]║[/]
  [{C_CYAN}]║[/]                                                      [{C_CYAN}]║[/]
  [{C_CYAN}]╚══════════════════════════════════════════════════════╝[/]
""",
        border_style=C_CYAN,
        padding=(0, 0),
    )
    console.print(Align.center(about_panel))

def show_exit_banner():
    """Display the exit banner with branding."""
    exit_panel = Panel(
        f"[{C_CYAN}]GitHub[/]    : [{C_WHITE}]https://github.com/cyberkallan[/]\n"
        f"[{C_CYAN}]Instagram[/] : [{C_PURPLE}]@imarjunarz[/]\n"
        f"[{C_CYAN}]Author[/]    : [{C_YELLOW}]Arjun T M (CyberKallan)[/]\n"
        f"\n[{C_DIM}]Stay ethical and happy hacking! 🚀[/]",
        title=f"[{C_GREEN}]⬡ Thanks for using CK-RECON[/]",
        border_style=C_CYAN,
        padding=(1, 4),
        width=60,
    )
    console.print()
    console.print(Align.center(exit_panel))
    console.print()
def show_intelligence_tips(engine):
    """Built-in intelligence — analyze results and provide smart recommendations."""
    console.print(f"\n[{C_CYAN}]🧠 CK-INTEL — Smart Analysis[/]\n")
    tips = []
    
    # Analyze results and generate tips
    score_data = engine.results.get("risk_score", {})
    score = score_data.get("score", 100)
    
    if score < 50:
        tips.append(("CRITICAL", "Target has significant security issues. Prioritize fixing SSL and security headers.", C_RED))
    
    ports = engine.results.get("ports", [])
    if ports:
        risky = [p for p in ports if isinstance(p, dict) and p.get("port") in (21, 23, 3389, 5900, 27017, 6379)]
        if risky:
            tip_ports = ', '.join([f"{p['port']} ({p.get('service','')})" for p in risky])
            tips.append(("HIGH", f"Dangerous ports open: {tip_ports}. These should be firewalled.", C_RED))
    
    headers_data = engine.results.get("headers", {})
    if headers_data and headers_data.get("score", 100) < 40:
        tips.append(("MEDIUM", "Security headers are weak. Add HSTS, CSP, X-Frame-Options at minimum.", C_YELLOW))
    
    ssl_data = engine.results.get("ssl", {})
    if ssl_data and not ssl_data.get("valid"):
        tips.append(("HIGH", "SSL certificate is invalid. Fix immediately — browsers will block visitors.", C_RED))
    
    waf = engine.results.get("waf", [])
    if not waf:
        tips.append(("INFO", "No WAF detected. Consider Cloudflare or AWS WAF for DDoS protection.", C_BLUE))
    
    tech = engine.results.get("technologies", [])
    if "WordPress" in tech:
        tips.append(("INFO", "WordPress detected. Check for plugin vulnerabilities with WPScan.", C_BLUE))
    
    subs = engine.results.get("subdomains", [])
    if len(subs) > 20:
        tips.append(("INFO", f"{len(subs)} subdomains found. Review for unused/forgotten subdomains (subdomain takeover risk).", C_BLUE))
    
    admin = engine.results.get("admin_panels", [])
    if admin:
        open_panels = [a for a in admin if isinstance(a, dict) and a.get("status") == 200]
        if open_panels:
            tips.append(("HIGH", f"{len(open_panels)} admin panel(s) publicly accessible! Restrict access immediately.", C_RED))
    
    dns_data = engine.results.get("dns", {})
    if dns_data and not any("v=DMARC1" in str(t) for t in dns_data.get("TXT", [])):
        tips.append(("MEDIUM", "No DMARC record. Email spoofing is possible. Add a DMARC policy.", C_YELLOW))
    
    seo = engine.results.get("seo", {})
    if seo and seo.get("score", 100) < 50:
        tips.append(("INFO", f"SEO score is {seo.get('score')}/100. Missing meta tags hurt search rankings.", C_BLUE))
    
    perf = engine.results.get("performance", {})
    if perf and perf.get("avg_response_time", 0) > 3:
        tips.append(("INFO", f"Slow response time ({perf.get('avg_response_time', 0):.1f}s). Consider CDN or server optimization.", C_YELLOW))
    
    if not tips:
        tips.append(("OK", "No major issues detected. Target looks well-configured.", C_GREEN))
    
    for severity, tip, color in tips:
        console.print(f"  [{color}][{severity}][/] {tip}")
    
    console.print()
    
    # Auto-suggest next actions
    console.print(f"  [{C_CYAN}]💡 Suggested Next Steps:[/]")
    if not engine.results.get("ports"):
        console.print(f"    [{C_DIM}]→ Run port scan for deeper network analysis[/]")
    if not engine.results.get("subdomains"):
        console.print(f"    [{C_DIM}]→ Run subdomain discovery to map attack surface[/]")
    if not engine.results.get("dorks"):
        console.print(f"    [{C_DIM}]→ Run Google dorking for exposed sensitive files[/]")
    if not engine.results.get("admin_panels"):
        console.print(f"    [{C_DIM}]→ Run admin panel finder to check for exposed panels[/]")
    console.print()


# ═══════════════════════════════════════════════════════════════
#  SECTION 8: WEB DASHBOARD
# ═══════════════════════════════════════════════════════════════

def launch_web_dashboard(port=8080):
    """Launch the web dashboard using Flask or fallback to built-in server."""
    web_dir = Path(__file__).parent / "web"
    if not web_dir.exists():
        console.print(f"  [{C_YELLOW}]⚡ Web dashboard files not found in ./web/[/]")
        console.print(f"  [{C_DIM}]Make sure the 'web/' directory exists with index.html[/]")
        return

    try:
        from flask import Flask, jsonify, request, send_from_directory
        app = Flask(__name__, static_folder=str(web_dir))

        @app.route("/")
        def index():
            return send_from_directory(str(web_dir), "index.html")

        @app.route("/<path:path>")
        def static_files(path):
            return send_from_directory(str(web_dir), path)

        @app.route("/api/scan", methods=["POST"])
        def api_scan():
            data = request.json
            target = data.get("target", "")
            profile = data.get("profile", "quick")
            if not target:
                return jsonify({"error": "No target specified"}), 400

            engine = ScanEngine(target)
            if profile == "full":
                engine.run_full()
            elif profile == "web":
                engine.run_web_analysis()
            elif profile == "osint":
                engine.run_osint()
            else:
                engine.run_quick()
            engine.finalize()

            return jsonify({
                "target": engine.target,
                "ip": engine.ip,
                "scan_time": format_duration(engine.scan_time),
                "results": engine.results,
            })

        @app.route("/api/info")
        def api_info():
            return jsonify({
                "tool": TOOL_NAME,
                "version": TOOL_VERSION,
                "author": __author__,
                "github": __github__,
            })

        console.print(f"\n  [{C_GREEN}]✓ Web Dashboard starting...[/]")
        console.print(f"  [{C_CYAN}]→ Open: [{C_WHITE}]http://localhost:{port}[/]")
        console.print(f"  [{C_DIM}]Press Ctrl+C to stop[/]\n")

        import webbrowser
        webbrowser.open(f"http://localhost:{port}")
        app.run(host="0.0.0.0", port=port, debug=False)

    except ImportError:
        console.print(f"  [{C_YELLOW}]⚡ Flask not installed. Using built-in server...[/]")
        console.print(f"  [{C_CYAN}]→ Open: [{C_WHITE}]http://localhost:{port}[/]")
        console.print(f"  [{C_DIM}]Press Ctrl+C to stop[/]\n")

        import http.server
        import webbrowser

        os.chdir(str(web_dir))
        handler = http.server.SimpleHTTPRequestHandler
        webbrowser.open(f"http://localhost:{port}")

        with http.server.HTTPServer(("0.0.0.0", port), handler) as httpd:
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                console.print(f"\n  [{C_YELLOW}]Server stopped.[/]")


# ═══════════════════════════════════════════════════════════════
#  SECTION 9: CLI ARGUMENT PARSER
# ═══════════════════════════════════════════════════════════════

def build_parser():
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="ck_recon",
        description=f"{TOOL_NAME} v{TOOL_VERSION} {TOOL_CODENAME} — Advanced OSINT Reconnaissance Framework by {__author__}",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(f"""
examples:
  python ck_recon.py                             Interactive menu
  python ck_recon.py -t example.com              Quick scan
  python ck_recon.py -t example.com --full       Full scan (all modules)
  python ck_recon.py -t example.com -m dns,ports Custom modules
  python ck_recon.py -t example.com --stealth    Stealth mode (slower)
  python ck_recon.py -t 93.184.216.34            Scan an IP
  python ck_recon.py --web                       Launch web dashboard
  python ck_recon.py -t example.com -o report    Save JSON + HTML report

author: {__author__} | {__github__}
        """)
    )

    # Target
    parser.add_argument("-t", "--target", help="Target domain or IP address")

    # Scan profiles
    profiles = parser.add_mutually_exclusive_group()
    profiles.add_argument("--quick", action="store_true", help="Quick scan (IP + DNS + SSL + Headers)")
    profiles.add_argument("--full", action="store_true", help="Full scan (all 16 modules)")
    profiles.add_argument("--web-scan", action="store_true", help="Web analysis (SSL + WAF + Tech + Dirs)")
    profiles.add_argument("--osint", action="store_true", help="OSINT harvest (Emails + Subs + WHOIS)")
    profiles.add_argument("--network", action="store_true", help="Network recon (IP + DNS + Ports)")

    # Module selection
    parser.add_argument("-m", "--modules", help="Comma-separated modules: ip,whois,dns,rdns,subdomains,ports,ssl,headers,waf,tech,methods,dirs,robots,emails,cookies,links")

    # Performance
    parser.add_argument("--threads", type=int, default=100, help="Number of threads (default: 100)")
    parser.add_argument("--timeout", type=int, default=5, help="Connection timeout in seconds (default: 5)")
    parser.add_argument("--stealth", action="store_true", help="Stealth mode (slower, less detectable)")

    # Output
    parser.add_argument("-o", "--output", help="Output file path (without extension)")
    parser.add_argument("--format", choices=["json", "html", "txt", "csv", "pdf", "both", "all"], default="both", help="Report format (default: both). Use 'all' for all formats.")

    # Proxy
    parser.add_argument("--proxy", help="Proxy URL (e.g., socks5://127.0.0.1:9050)")

    # Web dashboard
    parser.add_argument("--web", action="store_true", help="Launch web dashboard")
    parser.add_argument("--port", type=int, default=8080, help="Web dashboard port (default: 8080)")

    # Misc
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    parser.add_argument("-q", "--quiet", action="store_true", help="Minimal output")
    parser.add_argument("--version", action="version", version=f"{TOOL_NAME} v{TOOL_VERSION} {TOOL_CODENAME}")

    return parser


# ═══════════════════════════════════════════════════════════════
#  SECTION 10: MAIN ENTRY POINT
# ═══════════════════════════════════════════════════════════════

def main():
    """Main entry point."""
    parser = build_parser()
    args = parser.parse_args()

    # Web dashboard mode
    if args.web:
        show_banner()
        launch_web_dashboard(args.port)
        return

    # No target = interactive mode
    if not args.target:
        interactive_menu()
        return

    # CLI scan mode
    show_banner()
    show_system_info()

    config = {
        **DEFAULT_CONFIG,
        "threads": args.threads,
        "timeout": args.timeout,
        "stealth_mode": args.stealth,
        "proxy": args.proxy,
    }

    if args.stealth:
        config["threads"] = min(config["threads"], 20)
        console.print(f"  [{C_YELLOW}]⚡ Stealth mode enabled — reduced speed, lower footprint[/]\n")

    engine = ScanEngine(args.target, config)

    console.print(Rule(f"[{C_CYAN}]Target: {engine.target}[/]", style=C_CYAN))
    console.print(f"  [{C_DIM}]Target:[/] [{C_CYAN}]{engine.target}[/] | [{C_DIM}]IP:[/] [{C_GREEN}]{engine.ip or 'N/A'}[/] | [{C_DIM}]Threads:[/] [{C_GREEN}]{config['threads']}[/]")
    console.print()

    # Run scan based on profile
    if args.modules:
        modules = [m.strip() for m in args.modules.split(",")]
        engine.run_custom(modules)
    elif args.full:
        engine.run_full()
    elif args.web_scan:
        engine.run_web_analysis()
    elif args.osint:
        engine.run_osint()
    elif args.network:
        engine.run_network()
    else:
        engine.run_quick()

    engine.finalize()

    # Save reports
    if args.output:
        output_base = args.output
    else:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_base = f"reports/{engine.target}_{ts}"

    Path("reports").mkdir(exist_ok=True)

    if args.format in ("json", "both", "all"):
        save_json_report(engine, f"{output_base}.json")
    if args.format in ("html", "both", "all"):
        save_html_report(engine, f"{output_base}.html")
    if args.format in ("txt", "all"):
        save_txt_report(engine, f"{output_base}.txt")
    if args.format in ("csv", "all"):
        save_csv_report(engine, f"{output_base}.csv")
    if args.format in ("pdf", "all"):
        save_pdf_report(engine, f"{output_base}.pdf")

    show_exit_banner()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        show_exit_banner()
        sys.exit(0)
    except Exception as e:
        console.print(f"\n  [{C_RED}]Fatal error: {e}[/]")
        console.print(f"  [{C_DIM}]{traceback.format_exc()}[/]")
        sys.exit(1)
