#!/usr/bin/env python3
"""Entry point for the Lock Indicator application."""

import signal
import sys

from .monitor import LockKeyMonitor
from .popup import LockIndicatorPopup


def main():
    """Main entry point."""
    popup = LockIndicatorPopup()
    
    def on_lock_state_changed(lock_name: str, is_active: bool):
        """Callback when a lock key state changes."""
        popup.show_indicator(lock_name, is_active)
    
    monitor = LockKeyMonitor(on_lock_state_changed)
    
    def signal_handler(sig, frame):
        monitor.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    print("Lock Indicator started. Press Ctrl+C to stop.")
    
    try:
        monitor.start()
    except KeyboardInterrupt:
        pass
    finally:
        monitor.stop()


if __name__ == "__main__":
    main()
