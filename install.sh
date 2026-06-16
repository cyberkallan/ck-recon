#!/bin/bash
# ═══════════════════════════════════════════════════════
#  CK-RECON v3.0 ULTRA — Installer
#  Works on: Kali Linux | Parrot OS | Ubuntu | Debian |
#            Arch | Fedora | Termux (Android)
#
#  Author: CyberKallan (Arjun T M)
#  GitHub: github.com/cyberkallan
# ═══════════════════════════════════════════════════════

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
WHITE='\033[1;37m'
NC='\033[0m'

echo ""
echo -e "${CYAN}   ██████╗██╗  ██╗     ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗${NC}"
echo -e "${CYAN}  ██╔════╝██║ ██╔╝     ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║${NC}"
echo -e "${CYAN}  ██║     █████╔╝█████╗██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║${NC}"
echo -e "${CYAN}  ██║     ██╔═██╗╚════╝██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║${NC}"
echo -e "${CYAN}  ╚██████╗██║  ██╗     ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║${NC}"
echo -e "${CYAN}   ╚═════╝╚═╝  ╚═╝     ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝╚═╝  ╚═══╝${NC}"
echo ""
echo -e "${WHITE}  Advanced OSINT Reconnaissance Framework${NC}"
echo -e "${CYAN}  Installer v3.0 — by @cyberkallan${NC}"
echo ""

# Detect platform
PLATFORM="linux"
if [ -d "/data/data/com.termux" ]; then
    PLATFORM="termux"
    echo -e "${GREEN}[✓] Platform: Termux (Android)${NC}"
elif [ -f "/etc/kali-release" ]; then
    echo -e "${GREEN}[✓] Platform: Kali Linux${NC}"
elif [ -f "/etc/parrot-release" ]; then
    echo -e "${GREEN}[✓] Platform: Parrot OS${NC}"
else
    echo -e "${GREEN}[✓] Platform: Linux ($(uname -s))${NC}"
fi

# Check Python
echo -e "${CYAN}[*] Checking Python...${NC}"
if command -v python3 &> /dev/null; then
    PY=$(python3 --version)
    echo -e "${GREEN}[✓] $PY${NC}"
else
    echo -e "${RED}[✗] Python 3 not found!${NC}"
    if [ "$PLATFORM" = "termux" ]; then
        echo -e "${YELLOW}[*] Installing Python for Termux...${NC}"
        pkg install python -y
    else
        echo -e "${YELLOW}[*] Installing Python...${NC}"
        sudo apt-get install python3 python3-pip -y 2>/dev/null || \
        sudo yum install python3 python3-pip -y 2>/dev/null || \
        sudo pacman -S python python-pip --noconfirm 2>/dev/null
    fi
fi

# Check pip
echo -e "${CYAN}[*] Checking pip...${NC}"
if command -v pip3 &> /dev/null; then
    echo -e "${GREEN}[✓] pip3 found${NC}"
elif command -v pip &> /dev/null; then
    echo -e "${GREEN}[✓] pip found${NC}"
else
    echo -e "${YELLOW}[*] Installing pip...${NC}"
    if [ "$PLATFORM" = "termux" ]; then
        pip install --upgrade pip 2>/dev/null || true
    else
        sudo apt-get install python3-pip -y 2>/dev/null || true
    fi
fi

# Install dependencies
echo -e "${CYAN}[*] Installing Python dependencies...${NC}"
if [ "$PLATFORM" = "termux" ]; then
    pip install -r requirements.txt 2>/dev/null || pip3 install -r requirements.txt
else
    pip3 install -r requirements.txt 2>/dev/null || pip install -r requirements.txt
fi
echo -e "${GREEN}[✓] Dependencies installed${NC}"

# Make executable
chmod +x ck_recon.py
echo -e "${GREEN}[✓] Made ck_recon.py executable${NC}"

# Create alias/symlink
INSTALL_DIR=$(pwd)
ALIAS_CMD="alias ck-recon='python3 ${INSTALL_DIR}/ck_recon.py'"

if [ "$PLATFORM" = "termux" ]; then
    SHELL_RC="$HOME/.bashrc"
    # Also try zshrc
    if [ -f "$HOME/.zshrc" ]; then
        SHELL_RC="$HOME/.zshrc"
    fi
else
    SHELL_RC="$HOME/.bashrc"
    if [ -f "$HOME/.zshrc" ]; then
        SHELL_RC="$HOME/.zshrc"
    fi
fi

# Add alias if not already present
if ! grep -q "ck-recon" "$SHELL_RC" 2>/dev/null; then
    echo "" >> "$SHELL_RC"
    echo "# CK-RECON by CyberKallan" >> "$SHELL_RC"
    echo "$ALIAS_CMD" >> "$SHELL_RC"
    echo -e "${GREEN}[✓] Alias 'ck-recon' added to $SHELL_RC${NC}"
else
    echo -e "${YELLOW}[!] Alias already exists in $SHELL_RC${NC}"
fi

# Create reports directory
mkdir -p reports
echo -e "${GREEN}[✓] Reports directory created${NC}"

echo ""
echo -e "${GREEN}════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  ✅ CK-RECON installed successfully!${NC}"
echo -e "${GREEN}════════════════════════════════════════════════${NC}"
echo ""
echo -e "${WHITE}  Usage:${NC}"
echo -e "${CYAN}    python3 ck_recon.py${NC}                  ${WHITE}# Interactive menu${NC}"
echo -e "${CYAN}    python3 ck_recon.py -t example.com${NC}   ${WHITE}# Quick scan${NC}"
echo -e "${CYAN}    python3 ck_recon.py -t example.com --full${NC} ${WHITE}# Full scan${NC}"
echo -e "${CYAN}    python3 ck_recon.py --web${NC}            ${WHITE}# Web dashboard${NC}"
echo ""
echo -e "${YELLOW}  After restart, you can also use:${NC}"
echo -e "${CYAN}    ck-recon -t example.com${NC}"
echo ""
echo -e "${CYAN}  by @cyberkallan | arjunarz.in 🔥${NC}"
echo ""
