"""
main.py
Entry point for 5G NR Signal Generator & Sri Lanka Carrier Diagnostic Suite.
Checks dependencies and launches the PyQt6 GUI application.
"""

import sys
import os

def check_dependencies():
    missing = []
    try:
        import PyQt6
    except ImportError:
        missing.append("PyQt6")
    try:
        import matplotlib
    except ImportError:
        missing.append("matplotlib")
    try:
        import numpy
    except ImportError:
        missing.append("numpy")
    try:
        import scipy
    except ImportError:
        missing.append("scipy")
    try:
        import psutil
    except ImportError:
        missing.append("psutil")

    if missing:
        print(f"[!] Missing required Python packages: {', '.join(missing)}")
        print(f"[+] Run: pip install {' '.join(missing)}")
        return False
    return True

if __name__ == "__main__":
    if check_dependencies():
        from app_gui import main
        main()
    else:
        sys.exit(1)
