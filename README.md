# Lock Indicator

A lightweight, modern visual indicator for **Caps Lock** and **Num Lock** status on Linux/Ubuntu. Perfect for keyboards without LED indicators!

Shows a sleek, semi-transparent popup at the bottom center of your active screen whenever you toggle Caps Lock or Num Lock.

![Platform](https://img.shields.io/badge/Platform-Linux-blue) ![Python](https://img.shields.io/badge/Python-3.8+-green)

## Features

- 🔔 **Instant visual feedback** when toggling Caps Lock or Num Lock
- ⏱️ **Auto-dismiss** - popup disappears after 1 second
- 🎯 **Smart positioning** - appears at bottom center of your active screen
- 🖥️ **Multi-monitor support** - automatically detects which screen you're using
- 🚀 **Lightweight** - minimal resource usage, event-driven (no polling)
- 💫 **Semi-transparent** - modern look with dark themed popup
- ✅ **Accurate state** - shows correct ON/OFF indicator with 50ms timing fix

## How It Works

When you press Caps Lock or Num Lock, a compact popup appears at the bottom center of your active screen:

```
┌────────────────────┐
│ 🔠 Caps Lock: ON   │
└────────────────────┘
```

The popup automatically disappears after 1 second and updates immediately if you press the key again.

## Requirements

- Ubuntu 20.04+ / Linux
- Python 3.8+
- evdev (for keyboard monitoring)
- yad (for popup display)
- xdotool (for multi-screen support)

## Installation

### Quick Install

```bash
# Install dependencies
sudo apt install python3-evdev yad xdotool

# Add yourself to the input group
sudo usermod -aG input $USER

# Clone and install
git clone https://github.com/YOUR_USERNAME/lock_indicator.git
cd lock_indicator
./install.sh
```

**Important:** Log out and log back in after adding yourself to the `input` group.

### Manual Installation

1. Install dependencies:

```bash
sudo apt install python3-evdev yad xdotool
```

2. Add your user to the `input` group:

```bash
sudo usermod -aG input $USER
```

3. **Log out and log back in** for group changes to take effect.

4. Run the indicator:

```bash
cd lock_indicator
/usr/bin/python3 -m src.main
```

## Usage

After installation, the indicator starts automatically on login.

### Manual Start

```bash
lock-indicator
```

### Run from Source

```bash
cd lock_indicator
/usr/bin/python3 -m src.main
```

> **Note:** Use `/usr/bin/python3` (system Python) if you have conda or a virtual environment active.

## Uninstallation

```bash
./install.sh --uninstall
```

## Troubleshooting

### "No keyboard devices found"

This means the application doesn't have permission to read keyboard events.

**Solution:** Add your user to the `input` group and re-login:

```bash
sudo usermod -aG input $USER
# Log out and log back in
```

### Popup doesn't appear

1. Make sure yad is installed: `sudo apt install yad`
2. Test yad: `yad --text="Test" --timeout=1 --no-buttons --undecorated`

### Popup appears on wrong screen (multi-monitor)

Install xdotool for active screen detection: `sudo apt install xdotool`

### Popup not transparent

Transparency requires a compositor. If you're on Ubuntu with desktop effects enabled, it should work automatically. Otherwise, install a compositor like picom: `sudo apt install picom`

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Keyboard monitoring via [python-evdev](https://python-evdev.readthedocs.io/)
- Popup display via [YAD (Yet Another Dialog)](https://github.com/v1cont/yad)
- Screen detection via xdotool and xrandr

---

Made with ❤️ for people with indicator-less keyboards

**Enjoy your new lock indicator!** 🎉
