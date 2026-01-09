"""Simple OSD popup for displaying lock key status."""

import subprocess
import os
import re
import tempfile


class LockIndicatorPopup:
    """Shows lock key status using a simple OSD."""

    def __init__(self, app=None):
        self.env = os.environ.copy()
        self._create_css_file()

    def _create_css_file(self):
        """Create a CSS file for styling the popup with transparency."""
        css_content = """
        window {
            background-color: rgba(30, 30, 45, 0.90);
            height: 40px;
            border-radius: 12px;
        }
        
        label {
            color: rgba(255, 255, 255, 0.95);
        }
        """
        
        self.css_file = tempfile.NamedTemporaryFile(mode='w', suffix='.css', delete=False)
        self.css_file.write(css_content)
        self.css_file.close()

    def _get_active_screen_geometry(self):
        """Get geometry of the screen containing the active window."""
        try:
            # Get active window position
            result = subprocess.run(
                ["xdotool", "getactivewindow", "getwindowgeometry"],
                capture_output=True,
                text=True,
                env=self.env
            )
            
            # Parse window position
            pos_match = re.search(r'Position: (\d+),(\d+)', result.stdout)
            if not pos_match:
                return self._get_primary_screen_geometry()
            
            win_x = int(pos_match.group(1))
            win_y = int(pos_match.group(2))
            
            # Get all screen geometries
            result = subprocess.run(
                ["xrandr", "--current"],
                capture_output=True,
                text=True,
                env=self.env
            )
            
            # Find which screen contains the window
            for line in result.stdout.split('\n'):
                if ' connected' in line:
                    match = re.search(r'(\d+)x(\d+)\+(\d+)\+(\d+)', line)
                    if match:
                        width = int(match.group(1))
                        height = int(match.group(2))
                        x_offset = int(match.group(3))
                        y_offset = int(match.group(4))
                        
                        # Check if window is on this screen
                        if (x_offset <= win_x < x_offset + width and
                            y_offset <= win_y < y_offset + height):
                            return width, height, x_offset, y_offset
            
        except:
            pass
        
        return self._get_primary_screen_geometry()

    def _get_primary_screen_geometry(self):
        """Get primary screen geometry as fallback."""
        try:
            result = subprocess.run(
                ["xrandr", "--current"],
                capture_output=True,
                text=True,
                env=self.env
            )
            
            for line in result.stdout.split('\n'):
                if ' connected primary' in line or ' connected' in line:
                    match = re.search(r'(\d+)x(\d+)\+(\d+)\+(\d+)', line)
                    if match:
                        width = int(match.group(1))
                        height = int(match.group(2))
                        x_offset = int(match.group(3))
                        y_offset = int(match.group(4))
                        return width, height, x_offset, y_offset
        except:
            pass
        
        # Ultimate fallback
        return 1920, 1080, 0, 0

    def show_indicator(self, lock_name: str, is_active: bool):
        """Show OSD with current lock state."""
        if lock_name == "Caps Lock":
            icon = "🔠" if is_active else "🔡"
        else:
            icon = "🔢" if is_active else "🔤"
        
        status = "ON" if is_active else "OFF"
        text = f"{icon} {lock_name}: {status}"
        
        # Get active screen geometry
        screen_width, screen_height, screen_x, screen_y = self._get_active_screen_geometry()
        
        # Calculate position for bottom center of active screen
        popup_width = 240
        popup_height = 40
        x = screen_x + (screen_width - popup_width) // 2
        y = screen_y + screen_height - popup_height - 40
        
        # Use yad for better control
        if os.path.exists("/usr/bin/yad"):
            env = self.env.copy()
            env['GTK2_RC_FILES'] = self.css_file.name
            
            subprocess.Popen([
                "yad",
                "--undecorated",
                "--no-buttons",
                "--text", f"<span size='x-large'><b>{text}</b></span>",
                "--text-align=center",
                "--vertical-align=center",
                "--horizontal-align=center",
                "--center",
                "--width", str(popup_width),
                "--height", str(popup_height),
                "--timeout=1",
                "--skip-taskbar",
                "--on-top",
                "--fixed",
                "--no-focus",
                "--borders=10",
                f"--geometry={popup_width}x{popup_height}+{x}+{y}"
            ], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            # Fallback to zenity
            subprocess.Popen([
                "zenity",
                "--info",
                "--title=",
                "--no-wrap",
                "--text", text,
                "--timeout=1",
                "--width=240"
            ], env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
