<div align="center">

```
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║   ██████╗██╗  ██╗     ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗      ║
║  ██╔════╝██║ ██╔╝     ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║     ║
║  ██║     █████╔╝█████╗██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║     ║
║  ██║     ██╔═██╗╚════╝██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║     ║
║  ╚██████╗██║  ██╗     ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║     ║
║   ╚═════╝╚═╝  ╚═╝     ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝╚═╝  ╚═══╝    ║
║                                                                          ║
║        CK-RECON v3.0 ULTRA — Advanced OSINT Reconnaissance Framework    ║
║                           by @cyberkallan                                ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
```

[![GitHub stars](https://img.shields.io/github/stars/cyberkallan/ck-recon?style=for-the-badge&logo=github&color=00f0ff&logoColor=00f0ff)](https://github.com/cyberkallan/ck-recon/stargazers)
[![License](https://img.shields.io/badge/License-GPL--3.0-a855f7?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8+-22c55e?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-Termux%20%7C%20Kali%20%7C%20Windows-ff9f43?style=for-the-badge)]()

**Advanced OSINT reconnaissance framework with 16 scanning modules, interactive terminal UI, web dashboard, and cross-platform support.**

[⚡ Quick Start](#-quick-start) • [📖 Features](#-16-scanning-modules) • [🖥️ Usage](#-usage) • [📸 Screenshots](#-interactive-menu)

</div>

---

## 🔥 What is CK-RECON?

CK-RECON is a **professional-grade OSINT reconnaissance framework** built in Python. It combines 16 powerful scanning modules with a beautiful terminal UI, interactive menus, and an optional web dashboard — all in a single file.

```bash
# One command. Full recon.
python ck_recon.py -t example.com --full
```

> ⚠️ **For authorized testing only.** Always get proper permission before scanning targets.

---

## ✨ 16 Scanning Modules

| # | Module | What It Does | Source |
|---|--------|-------------|--------|
| 01 | **IP Intelligence** | Geolocation, ISP, ASN, proxy/VPN detection | ip-api.com |
| 02 | **WHOIS Lookup** | Registrar, dates, nameservers, organization | python-whois |
| 03 | **DNS Enumeration** | A, AAAA, MX, NS, TXT, CNAME, SOA, SRV, CAA | dnspython |
| 04 | **Reverse DNS** | PTR record / hostname resolution | socket |
| 05 | **Subdomain Discovery** | CT logs + DNS brute-force (500+ wordlist) | crt.sh + dns |
| 06 | **Port Scanner** | TCP scan (100 ports), banner grabbing, service detection | socket |
| 07 | **SSL/TLS Analysis** | Certificate chain, ciphers, TLS version, expiry | ssl module |
| 08 | **Security Headers** | 10 header checks with scoring (HSTS, CSP, XFO...) | requests |
| 09 | **WAF Detection** | 12 WAF signatures (Cloudflare, AWS, Akamai, Sucuri...) | response analysis |
| 10 | **Technology Detection** | 20 tech signatures (WordPress, React, Nginx, PHP...) | HTTP analysis |
| 11 | **HTTP Methods** | Test GET, POST, PUT, DELETE, TRACE, OPTIONS, HEAD | requests |
| 12 | **Directory Scanner** | 200+ path brute-force (/admin, .git, .env, backup...) | requests |
| 13 | **Robots.txt & Sitemap** | Parse hidden paths and sitemaps | requests |
| 14 | **Email Harvester** | Extract emails from target pages | regex |
| 15 | **Cookie Analysis** | Secure, HttpOnly, SameSite flag audit | requests |
| 16 | **Link Extractor** | Internal/external links, JS files, social media | regex |

Plus **Risk Assessment** — automated scoring with issue breakdown.

---

## 🖥️ Interactive Menu

```
╔════════════════════════════════════════════════════════╗
║  1  🎯  Quick Recon          IP + DNS + SSL + Headers  ║
║  2  🔥  Full Assault         All 16 modules            ║
║  3  🔍  Custom Scan          Pick your modules         ║
║  4  🔫  Port Scanner         TCP scan + banners        ║
║  5  🕸️   Web Analysis         SSL + WAF + Tech + Dirs   ║
║  6  📧  OSINT Harvest        Emails + Subs + WHOIS     ║
║  7  🌐  Network Recon        IP + DNS + Ports + SSL    ║
║  8  🌐  Web Dashboard        Launch browser UI         ║
║  9  ⚙️   Settings             Threads, timeout, proxy   ║
║ 10  📖  About / Author       Credits & info            ║
║  0  🚪  Exit                                           ║
╚════════════════════════════════════════════════════════╝
```

---

## ⚡ Quick Start

### Termux (Android)
```bash
pkg install python git
git clone https://github.com/cyberkallan/ck-recon.git
cd ck-recon
bash install.sh
python ck_recon.py
```

### Kali Linux / Parrot / Ubuntu
```bash
git clone https://github.com/cyberkallan/ck-recon.git
cd ck-recon
sudo bash install.sh
python3 ck_recon.py
```

### Windows
```cmd
git clone https://github.com/cyberkallan/ck-recon.git
cd ck-recon
install.bat
py ck_recon.py
```

### Manual Install (Any Platform)
```bash
git clone https://github.com/cyberkallan/ck-recon.git
cd ck-recon
pip install -r requirements.txt
python ck_recon.py
```

---

## 📖 Usage

### Interactive Mode (Recommended)
```bash
python ck_recon.py
```
Opens the interactive menu — just pick an option and enter your target.

### CLI Mode
```bash
# Quick scan (4 modules)
python ck_recon.py -t example.com

# Full assault (all 16 modules)
python ck_recon.py -t example.com --full

# Web-focused analysis
python ck_recon.py -t example.com --web-scan

# OSINT harvest
python ck_recon.py -t example.com --osint

# Network recon
python ck_recon.py -t example.com --network

# Custom modules
python ck_recon.py -t example.com -m dns,ports,ssl,subdomains

# Stealth mode (slower, less detectable)
python ck_recon.py -t example.com --full --stealth

# Custom threads & timeout
python ck_recon.py -t example.com --full --threads 200 --timeout 10

# Use proxy (Tor etc.)
python ck_recon.py -t example.com --proxy socks5://127.0.0.1:9050

# Save report
python ck_recon.py -t example.com --full -o myreport --format both

# Launch web dashboard
python ck_recon.py --web --port 8080
```

### Scan Profiles

| Profile | Command | Modules |
|---------|---------|---------|
| **Quick** | `--quick` (default) | IP, DNS, SSL, Headers |
| **Full** | `--full` | All 16 modules |
| **Web** | `--web-scan` | SSL, Headers, WAF, Tech, Methods, Dirs, Robots, Cookies |
| **OSINT** | `--osint` | IP, WHOIS, DNS, Subdomains, Emails, Links |
| **Network** | `--network` | IP, DNS, Reverse DNS, Ports, SSL |
| **Custom** | `-m dns,ports` | Your choice |

---

## 📁 Project Structure

```
ck-recon/
├── ck_recon.py              # 🎯 Main tool (single file, ~2000 lines)
├── wordlists/
│   ├── subdomains.txt       # 500+ subdomain wordlist
│   └── directories.txt      # 200+ directory wordlist
├── web/
│   ├── index.html           # Web dashboard UI
│   ├── style.css            # Cyberpunk styling
│   └── script.js            # Dashboard logic
├── requirements.txt         # 5 Python packages
├── install.sh               # Linux/Termux installer
├── install.bat              # Windows installer
├── LICENSE                  # GPL v3
└── README.md                # This file
```

---

## 📊 Output & Reports

CK-RECON generates reports in two formats:

| Format | Description |
|--------|-------------|
| **JSON** | Machine-readable, importable to other tools |
| **HTML** | Beautiful dark-themed visual report |

Reports are saved to the `reports/` directory with timestamps.

---

## 🔧 Dependencies

Only **5 packages** — lightweight and cross-platform:

```
requests         # HTTP requests & sessions
dnspython        # DNS resolution & enumeration
python-whois     # WHOIS domain lookups
rich             # Beautiful terminal UI
flask            # Web dashboard (optional)
```

---

## 🛡️ Disclaimer

This tool is designed for **authorized security testing and educational purposes only**. The author is not responsible for any misuse. Always obtain proper authorization before scanning any target.

---

## 👨‍💻 Author

<div align="center">

### CyberKallan (Arjun T M)

**Certified Ethical Hacker & Pentester from Kerala 🇮🇳**

🏆 **Best Arctic Coder in Cybersecurity 2023 — India Book Record**

[![GitHub](https://img.shields.io/badge/GitHub-@cyberkallan-00f0ff?style=flat-square&logo=github)](https://github.com/cyberkallan)
[![Instagram](https://img.shields.io/badge/Instagram-@imarjunarz-a855f7?style=flat-square&logo=instagram)](https://instagram.com/imarjunarz)
[![YouTube](https://img.shields.io/badge/YouTube-CyberKallan-ff3366?style=flat-square&logo=youtube)](https://youtube.com/@cyberkallan2)
[![Website](https://img.shields.io/badge/Website-arjunarz.in-22c55e?style=flat-square&logo=safari)](https://arjunarz.in)

**⭐ Star this repo if you find it useful!**

</div>

---

## 📜 License

GNU General Public License v3.0 — see [LICENSE](LICENSE) for details.
