#!/bin/bash
#
# Lock Indicator Installation Script
# 
# Installs a visual indicator for Caps Lock and Num Lock keys
# Shows a popup at the bottom center of your active screen when toggled
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="$HOME/.local/share/lock-indicator"
BIN_DIR="$HOME/.local/bin"
AUTOSTART_DIR="$HOME/.config/autostart"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

check_dependencies() {
    info "Checking dependencies..."
    
    SYSTEM_PYTHON="/usr/bin/python3"
    MISSING_DEPS=""
    
    if [ ! -x "$SYSTEM_PYTHON" ]; then
        error "System Python 3 is required but not found at $SYSTEM_PYTHON"
    fi
    
    if ! command -v yad &> /dev/null; then
        MISSING_DEPS="$MISSING_DEPS yad"
    fi
    
    if ! command -v xdotool &> /dev/null; then
        MISSING_DEPS="$MISSING_DEPS xdotool"
    fi
    
    $SYSTEM_PYTHON -c "import evdev" 2>/dev/null || {
        MISSING_DEPS="$MISSING_DEPS python3-evdev"
    }
    
    if [ -n "$MISSING_DEPS" ]; then
        error "Missing dependencies:$MISSING_DEPS\nInstall with: sudo apt install$MISSING_DEPS"
    fi
    
    info "All dependencies satisfied."
}

setup_input_group() {
    if groups "$USER" | grep -q '\binput\b'; then
        info "User already in 'input' group."
    else
        warn "Adding user to 'input' group for keyboard access..."
        sudo usermod -aG input "$USER"
        warn "You need to log out and log back in for group changes to take effect."
    fi
}

install_files() {
    info "Installing application files..."
    
    mkdir -p "$INSTALL_DIR"
    mkdir -p "$BIN_DIR"
    mkdir -p "$AUTOSTART_DIR"
    
    cp -r "$SCRIPT_DIR/src" "$INSTALL_DIR/"
    
    cat > "$BIN_DIR/lock-indicator" << 'EOF'
#!/bin/bash
cd ~/.local/share/lock-indicator

# Check if we have input group access
if ! groups | grep -q '\binput\b'; then
    if groups "$USER" | grep -q '\binput\b'; then
        echo "Note: You're in the 'input' group but need to log out and back in."
        echo "Running with 'sg input' for now..."
        exec sg input -c "/usr/bin/python3 -m src.main $*"
    else
        echo "Error: Not in 'input' group. Run: sudo usermod -aG input \$USER"
        exit 1
    fi
fi

exec /usr/bin/python3 -m src.main "$@"
EOF
    chmod +x "$BIN_DIR/lock-indicator"
    
    cat > "$AUTOSTART_DIR/lock-indicator.desktop" << EOF
[Desktop Entry]
Type=Application
Name=Lock Indicator
Comment=Shows popup when Caps Lock or Num Lock is toggled
Exec=$BIN_DIR/lock-indicator
Icon=input-keyboard
Terminal=false
Categories=Utility;Accessibility;
StartupNotify=false
X-GNOME-Autostart-enabled=true
EOF
    
    info "Installation complete!"
}

print_usage() {
    echo ""
    echo -e "${GREEN}════════════════════════════════════════${NC}"
    echo -e "${GREEN}  Lock Indicator installed successfully!${NC}"
    echo -e "${GREEN}════════════════════════════════════════${NC}"
    echo ""
    echo "✓ Installed to: $INSTALL_DIR"
    echo "✓ Command: lock-indicator"
    echo "✓ Autostart: Enabled (starts on login)"
    echo ""
    echo -e "${GREEN}Features:${NC}"
    echo "  • Shows popup at bottom center of active screen"
    echo "  • 1 second auto-dismiss"
    echo "  • Multi-monitor support"
    echo "  • Semi-transparent design"
    echo ""
    if ! groups "$USER" | grep -q '\binput\b'; then
        echo -e "${YELLOW}⚠ IMPORTANT: Log out and log back in for keyboard access.${NC}"
        echo ""
    else
        echo "Run now: lock-indicator"
        echo ""
    fi
}

uninstall() {
    info "Uninstalling Lock Indicator..."
    
    # Stop any running instances
    pkill -f "lock-indicator" 2>/dev/null || true
    
    # Remove installed files
    rm -rf "$INSTALL_DIR"
    rm -f "$BIN_DIR/lock-indicator"
    rm -f "$AUTOSTART_DIR/lock-indicator.desktop"
    
    info "Uninstallation complete!"
    echo ""
    echo "Note: If you want to remove yourself from the 'input' group, run:"
    echo "  sudo gpasswd -d \$USER input"
    echo ""
}

case "${1:-}" in
    --uninstall|-u)
        uninstall
        ;;
    --help|-h)
        echo "Lock Indicator Installer"
        echo ""
        echo "A visual indicator for Caps Lock and Num Lock status"
        echo "Shows a popup at bottom center of your active screen"
        echo ""
        echo "Usage: $0 [OPTIONS]"
        echo ""
        echo "Options:"
        echo "  (none)             Install Lock Indicator"
        echo "  --uninstall, -u    Uninstall Lock Indicator"
        echo "  --help, -h         Show this help message"
        echo ""
        echo "Requirements:"
        echo "  - python3-evdev    Keyboard event monitoring"
        echo "  - yad              Popup display"
        echo "  - xdotool          Multi-monitor support"
        echo ""
        echo "Install with: sudo apt install python3-evdev yad xdotool"
        ;;
    *)
        check_dependencies
        setup_input_group
        install_files
        print_usage
        ;;
esac
