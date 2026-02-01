# Battery Notification System 🔋

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.7+](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows-blue.svg)](https://www.microsoft.com/windows)

A smart, lightweight Windows battery notification system that keeps you informed about your battery health with custom sounds and modern notifications.

## ✨ Features

- 🔔 **Tiered Alerts**: Normal and Critical (≤10%) battery thresholds.
- 🔊 **Sound Notifications**: Play custom sounds for low and full battery.
- 🕒 **Time Estimation**: Shows estimated time remaining in notifications.
- 💤 **Snooze/Pause**: Temporary "Session Only" pause when notifications are annoying.
- ⚙️ **Configurable**: Easily adjust all thresholds and timing via `config.ini`.
- 🚀 **Transparent Operation**: Runs silently in the background with `pythonw.exe`.
- 🛡️ **Robustness**: Handles multiple instances, stale locks, and automatic logging.

## 📁 Project Structure

```text
Battery-Notification/
├── src/
│   └── battery_notification.py      # Main Python logic
├── sounds/                         # Audio files (.wav)
├── scripts/
│   ├── install.bat                 # One-click installer (recommended)
│   ├── uninstall.bat               # Clean uninstaller
│   ├── run.bat                     # Manual runner
│   ├── run_silent.vbs              # Silent background launcher
│   ├── pause_notifications.bat      # Pause alerts for session
│   └── resume_notifications.bat     # Resume alerts
├── config.ini.example              # Template configuration
├── requirements.txt                # Python dependencies
├── LICENSE                         # MIT License
└── .gitignore                      # Git exclusion rules
```

## 🚀 One-Click Setup (New Users)

1.  **Download the project** (Clone or ZIP).
2.  **Run the Installer**:
    Double-click `scripts\install.bat`.
    - It automatically checks for **Python** and installs it if missing.
    - It installs all required **libraries** (`psutil`, `winotify`).
    - It sets up the **automatic startup** so it runs whenever you boot your PC.
3.  **Start using**:
    The script will start automatically! You can also manually launch it using `scripts\run_silent.vbs`.

## 💤 Snooze / Pause Feature

If you need silence for the current session:
- **To Pause**: Run `scripts\pause_notifications.bat`.
- **To Resume**: Run `scripts\resume_notifications.bat`.
- **Auto-Reset**: The snooze state is automatically cleared when you reboot.

## ⚙️ Configuration

Customize thresholds by editing `config.ini` in the project root:

```ini
[Thresholds]
low_battery = 30
critical_battery = 10
full_battery = 80

[Timing]
reminder_interval = 300      # 5 minutes
check_interval = 60          # Check battery every minute
```

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
