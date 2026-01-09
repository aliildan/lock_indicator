"""Keyboard event monitoring for lock keys using evdev."""

import os
import select
from typing import Callable, Optional

from evdev import InputDevice, categorize, ecodes, list_devices


class LockKeyMonitor:
    """Monitors keyboard events for Caps Lock and Num Lock changes."""

    LOCK_KEYS = {
        ecodes.KEY_CAPSLOCK: "Caps Lock",
        ecodes.KEY_NUMLOCK: "Num Lock",
    }

    LED_MAPPING = {
        ecodes.KEY_CAPSLOCK: ecodes.LED_CAPSL,
        ecodes.KEY_NUMLOCK: ecodes.LED_NUML,
    }

    def __init__(self, callback: Callable[[str, bool], None]):
        """
        Initialize the monitor.
        
        Args:
            callback: Function called with (lock_name, is_active) when state changes.
        """
        self.callback = callback
        self.running = False
        self.devices: list[InputDevice] = []

    def find_keyboard_devices(self) -> list[InputDevice]:
        """Find all keyboard devices that support lock key LEDs."""
        keyboards = []
        
        for path in list_devices():
            try:
                device = InputDevice(path)
                capabilities = device.capabilities()
                
                if ecodes.EV_KEY in capabilities:
                    keys = capabilities[ecodes.EV_KEY]
                    if ecodes.KEY_CAPSLOCK in keys or ecodes.KEY_NUMLOCK in keys:
                        keyboards.append(device)
            except (PermissionError, OSError):
                continue
        
        return keyboards

    def get_lock_state(self, device: InputDevice, key_code: int) -> bool:
        """Get the current state of a lock key."""
        led_code = self.LED_MAPPING.get(key_code)
        if led_code is None:
            return False
        
        try:
            leds = device.leds()
            return led_code in leds
        except (OSError, AttributeError):
            return False

    def start(self):
        """Start monitoring keyboard events."""
        self.devices = self.find_keyboard_devices()
        
        if not self.devices:
            print("Error: No keyboard devices found. Try running with sudo or add user to 'input' group.")
            print("Run: sudo usermod -aG input $USER")
            return
        
        self.running = True
        
        device_map = {dev.fd: dev for dev in self.devices}
        
        while self.running:
            try:
                r, _, _ = select.select(self.devices, [], [], 0.5)
                
                for device in r:
                    try:
                        for event in device.read():
                            if event.type == ecodes.EV_KEY and event.value == 0:  # Key release
                                if event.code in self.LOCK_KEYS:
                                    import time
                                    time.sleep(0.05)  # Small delay for LED state to update
                                    lock_name = self.LOCK_KEYS[event.code]
                                    is_active = self.get_lock_state(device, event.code)
                                    self.callback(lock_name, is_active)
                    except (OSError, IOError):
                        continue
                        
            except (OSError, ValueError):
                if self.running:
                    self.devices = self.find_keyboard_devices()
                    device_map = {dev.fd: dev for dev in self.devices}

    def stop(self):
        """Stop monitoring keyboard events."""
        self.running = False
        
        for device in self.devices:
            try:
                device.close()
            except (OSError, IOError):
                pass
