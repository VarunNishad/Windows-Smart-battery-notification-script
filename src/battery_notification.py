import time
import psutil
import logging
import os
import sys
import signal
import atexit
import configparser
import platform
from pathlib import Path
from logging.handlers import RotatingFileHandler

# --- PLATFORM AND VERSION CHECKS ---
if platform.system() != 'Windows':
    print("ERROR: This script only runs on Windows.")
    print(f"Current platform: {platform.system()}")
    sys.exit(1)

if sys.version_info < (3, 7):
    print(f"ERROR: Python 3.7+ required. You have Python {sys.version_info.major}.{sys.version_info.minor}")
    sys.exit(1)

# Windows-specific imports (only after platform check)
try:
    import winsound
except ImportError:
    print("ERROR: winsound module not available. This requires Windows.")
    sys.exit(1)

# Try to import winotify (modern), fallback to win10toast (legacy)
try:
    from winotify import Notification, audio
    USE_WINOTIFY = True
except ImportError:
    try:
        from win10toast import ToastNotifier
        USE_WINOTIFY = False
    except ImportError:
        print("ERROR: No notification library found!")
        print("Please install using: pip install winotify psutil")
        sys.exit(1)

# --- CONFIGURATION ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
SOUND_DIR = os.path.join(PROJECT_DIR, "sounds")
LOG_FILE = os.path.join(PROJECT_DIR, "battery_notification.log")
LOCK_FILE = os.path.join(PROJECT_DIR, ".battery_lock")
CONFIG_FILE = os.path.join(PROJECT_DIR, "config.ini")
SNOOZE_FILE = os.path.join(PROJECT_DIR, ".snooze")

# Load configuration from config.ini
config = configparser.ConfigParser()
if os.path.exists(CONFIG_FILE):
    config.read(CONFIG_FILE)
    # Thresholds
    LOW_BATTERY_THRESHOLD = config.getint('Thresholds', 'low_battery', fallback=30)
    LOW_BATTERY_CLEAR = config.getint('Thresholds', 'low_battery_clear', fallback=35)
    CRITICAL_BATTERY_THRESHOLD = config.getint('Thresholds', 'critical_battery', fallback=10)
    CRITICAL_BATTERY_CLEAR = config.getint('Thresholds', 'critical_battery_clear', fallback=15)
    FULL_BATTERY_THRESHOLD = config.getint('Thresholds', 'full_battery', fallback=80)
    FULL_BATTERY_CLEAR = config.getint('Thresholds', 'full_battery_clear', fallback=75)
    # Timing
    REMINDER_INTERVAL = config.getint('Timing', 'reminder_interval', fallback=300)
    CRITICAL_REMINDER_INTERVAL = config.getint('Timing', 'critical_reminder_interval', fallback=60)
    CHECK_INTERVAL = config.getint('Timing', 'check_interval', fallback=60)
    # Sounds
    LOW_BATTERY_SOUND_FILE = config.get('Sounds', 'low_battery_sound', fallback='low_battery.wav')
    FULL_BATTERY_SOUND_FILE = config.get('Sounds', 'full_battery_sound', fallback='full_battery.wav')
    CRITICAL_BATTERY_SOUND_FILE = config.get('Sounds', 'critical_battery_sound', fallback='low_battery.wav')
else:
    # Default values if config.ini doesn't exist
    LOW_BATTERY_THRESHOLD = 30
    LOW_BATTERY_CLEAR = 35
    CRITICAL_BATTERY_THRESHOLD = 10
    CRITICAL_BATTERY_CLEAR = 15
    FULL_BATTERY_THRESHOLD = 80
    FULL_BATTERY_CLEAR = 75
    REMINDER_INTERVAL = 300
    CRITICAL_REMINDER_INTERVAL = 60
    CHECK_INTERVAL = 60
    LOW_BATTERY_SOUND_FILE = 'low_battery.wav'
    FULL_BATTERY_SOUND_FILE = 'full_battery.wav'
    CRITICAL_BATTERY_SOUND_FILE = 'low_battery.wav'

# Set up detailed logging with rotation (1 MB max, 3 backups)
log_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

# Rotating file handler - prevents log file from growing indefinitely
file_handler = RotatingFileHandler(
    LOG_FILE,
    maxBytes=1024*1024,  # 1 MB
    backupCount=3,
    encoding='utf-8'
)
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(log_formatter)

# Console handler for debugging
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(log_formatter)

# Configure root logger
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
logger.addHandler(file_handler)
logger.addHandler(console_handler)


def create_lock_file():
    """Create a lock file with current process ID"""
    try:
        with open(LOCK_FILE, 'w') as f:
            f.write(str(os.getpid()))
        logging.debug(f"Lock file created with PID: {os.getpid()}")
        return True
    except Exception as e:
        logging.error(f"Cannot create lock file: {e}")
        return False


def is_already_running():
    """Check if another instance is running using lock file"""
    if not os.path.exists(LOCK_FILE):
        return False
    
    try:
        with open(LOCK_FILE, 'r') as f:
            pid = int(f.read().strip())
        
        # Check if that process still exists
        if psutil.pid_exists(pid):
            try:
                proc = psutil.Process(pid)
                cmdline = ' '.join(proc.cmdline()).lower()
                if 'battery_notification' in cmdline:
                    logging.info(f"Another instance (PID {pid}) is already running")
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # Stale lock file, remove it
        os.remove(LOCK_FILE)
        logging.debug("Removed stale lock file")
        return False
        
    except Exception as e:
        logging.error(f"Error checking lock file: {e}")
        # Remove corrupted lock file
        try:
            os.remove(LOCK_FILE)
        except:
            pass
        return False


def cleanup_lock_file():
    """Remove lock file on exit"""
    try:
        if os.path.exists(LOCK_FILE):
            os.remove(LOCK_FILE)
            logging.info("Lock file removed")
    except Exception as e:
        logging.error(f"Error removing lock file: {e}")


def check_battery():
    """Get battery status with detailed logging"""
    try:
        battery = psutil.sensors_battery()
        if battery is None:
            logging.warning("No battery detected on this system")
            return None, None
        
        level = round(battery.percent)
        plugged = battery.power_plugged
        
        return level, plugged
    except Exception as e:
        logging.error(f"Error checking battery: {e}", exc_info=True)
        return None, None


def play_sound(sound_file):
    """Play notification sound"""
    if not os.path.exists(sound_file):
        logging.error(f"Sound file not found: {sound_file}")
        return False
    
    try:
        winsound.PlaySound(sound_file, winsound.SND_FILENAME | winsound.SND_ASYNC)
        logging.debug(f"Playing sound: {sound_file}")
        return True
    except Exception as e:
        logging.error(f"Error playing sound: {e}", exc_info=True)
        return False


def get_time_remaining():
    """Get estimated time remaining as formatted string"""
    try:
        battery = psutil.sensors_battery()
        if battery and battery.secsleft not in (psutil.POWER_TIME_UNLIMITED, psutil.POWER_TIME_UNKNOWN, -1):
            minutes = battery.secsleft // 60
            hours = minutes // 60
            mins = minutes % 60
            if hours > 0:
                return f"~{hours}h {mins}m remaining"
            else:
                return f"~{mins} min remaining"
    except Exception:
        pass
    return None


def notify_battery_level(level, plugged, sound_file, message_type=""):
    """Show notification with sound"""
    try:
        status_text = 'connected' if plugged else 'disconnected'
        
        if message_type:
            title = f"Battery {message_type}"
        else:
            title = "Battery Notification"
        
        # Build message with time remaining if available
        time_remaining = get_time_remaining()
        if time_remaining and not plugged:
            message = f"Battery level {level}% ({time_remaining})"
        else:
            message = f"Battery level {level}% and charger {status_text}."
        
        # Play sound first
        play_sound(sound_file)
        
        # Show notification
        if USE_WINOTIFY:
            # Modern winotify library
            toast = Notification(
                app_id="Battery Monitor",
                title=title,
                msg=message,
                duration="short"
            )
            toast.show()
            logging.info(f"Notification sent (winotify): {message_type} - {message}")
        else:
            # Legacy win10toast library
            toaster = ToastNotifier()
            toaster.show_toast(
                title, 
                message, 
                duration=10,
                threaded=True
            )
            logging.info(f"Notification sent (win10toast): {message_type} - {message}")
        
        return True
        
    except Exception as e:
        logging.error(f"Notification error: {e}", exc_info=True)
        return False


def verify_sound_files():
    """Verify sound files exist at startup"""
    low_battery_sound = os.path.join(SOUND_DIR, "low_battery.wav")
    full_battery_sound = os.path.join(SOUND_DIR, "full_battery.wav")
    
    all_present = True
    
    if not os.path.exists(low_battery_sound):
        logging.error(f"LOW BATTERY SOUND MISSING: {low_battery_sound}")
        all_present = False
    else:
        logging.info(f"Low battery sound found: {low_battery_sound}")
        
    if not os.path.exists(full_battery_sound):
        logging.error(f"FULL BATTERY SOUND MISSING: {full_battery_sound}")
        all_present = False
    else:
        logging.info(f"Full battery sound found: {full_battery_sound}")
    
    return all_present


def main():
    """Main monitoring loop"""
    
    def graceful_shutdown(signum=None, frame=None):
        """Handle shutdown signals gracefully"""
        if signum:
            logging.info(f"Received signal {signum}, shutting down gracefully...")
        cleanup_lock_file()
        logging.info("Battery Notification Script Ended")
        logging.info("=" * 60)
        sys.exit(0)
    
    # Register signal handlers for graceful shutdown
    signal.signal(signal.SIGTERM, graceful_shutdown)
    signal.signal(signal.SIGINT, graceful_shutdown)
    
    # Also cleanup on normal exit
    atexit.register(cleanup_lock_file)
    
    # --- STARTUP CLEANUP ---
    # Delete snooze file on startup (persistence is session-only)
    if os.path.exists(SNOOZE_FILE):
        try:
            os.remove(SNOOZE_FILE)
            logging.info("Startup: Cleared previous snooze state")
        except Exception as e:
            logging.error(f"Startup: Failed to clear snooze file: {e}")
            
    # Prevent multiple instances
    if is_already_running():
        print("Another instance is already running. Exiting.")
        logging.warning("Duplicate instance detected. Exiting.")
        sys.exit(0)
    
    # Create lock file
    if not create_lock_file():
        print("Cannot create lock file. Exiting.")
        sys.exit(1)
    
    # Log startup information
    logging.info("=" * 60)
    logging.info("Battery Notification Script Started")
    logging.info(f"Notification Library: {'winotify' if USE_WINOTIFY else 'win10toast'}")
    logging.info(f"Script Directory: {SCRIPT_DIR}")
    logging.info(f"Project Directory: {PROJECT_DIR}")
    logging.info(f"Sound Directory: {SOUND_DIR}")
    logging.info(f"Log File: {LOG_FILE}")
    logging.info(f"Process ID: {os.getpid()}")
    logging.info("=" * 60)
    
    # Verify sound files exist
    verify_sound_files()
    
    # Sound file paths (from config)
    low_battery_sound = os.path.join(SOUND_DIR, LOW_BATTERY_SOUND_FILE)
    full_battery_sound = os.path.join(SOUND_DIR, FULL_BATTERY_SOUND_FILE)
    critical_battery_sound = os.path.join(SOUND_DIR, CRITICAL_BATTERY_SOUND_FILE)
    
    # Initial battery check
    level, plugged = check_battery()
    if level is not None:
        status = "Connected" if plugged else "Disconnected"
        logging.info(f"Initial Battery Status - Level: {level}%, Charger: {status}")
    
    # State tracking
    critical_battery_active = False
    low_battery_active = False
    full_battery_active = False
    last_critical_reminder = None
    last_low_reminder = None
    last_full_reminder = None
    critical_reminder_count = 0
    low_reminder_count = 0
    full_reminder_count = 0
    last_log_time = time.time()
    
    try:
        while True:
            battery_level, plugged = check_battery()
            current_time = time.time()
            
            if battery_level is None:
                time.sleep(60)
                continue
            
            # === SNOOZE CHECK ===
            if os.path.exists(SNOOZE_FILE):
                if current_time - last_log_time >= 600:
                    logging.info(f"SNOOZED - Battery: {battery_level}%, Charger: {'Connected' if plugged else 'Disconnected'}")
                    last_log_time = current_time
                time.sleep(CHECK_INTERVAL)
                continue
            
            # Log status every 10 minutes
            if current_time - last_log_time >= 600:
                status_text = "Connected" if plugged else "Disconnected"
                logging.info(f"Battery Status - Level: {battery_level}%, Charger: {status_text}")
                last_log_time = current_time
            
            # === CRITICAL BATTERY LOGIC (≤ 10%, Unplugged) - Most urgent! ===
            if battery_level <= CRITICAL_BATTERY_THRESHOLD and not plugged:
                if not critical_battery_active:
                    # First critical battery notification
                    critical_battery_active = True
                    low_battery_active = False  # Critical takes priority
                    last_critical_reminder = current_time
                    critical_reminder_count = 0
                    logging.warning(f"CRITICAL BATTERY CONDITION STARTED - {battery_level}%")
                    notify_battery_level(battery_level, plugged, critical_battery_sound, "⚠️ CRITICAL: Battery Very Low")
                
                elif current_time - last_critical_reminder >= CRITICAL_REMINDER_INTERVAL:
                    # Send reminder every minute (more aggressive)
                    critical_reminder_count += 1
                    last_critical_reminder = current_time
                    logging.warning(f"Critical battery reminder #{critical_reminder_count} - {battery_level}%")
                    notify_battery_level(battery_level, plugged, critical_battery_sound, f"⚠️ CRITICAL #{critical_reminder_count}: Plug In Now!")
            
            elif critical_battery_active and (battery_level > CRITICAL_BATTERY_CLEAR or plugged):
                # Clear critical battery state
                logging.info(f"Critical battery condition CLEARED (Level: {battery_level}%, Plugged: {plugged})")
                critical_battery_active = False
                last_critical_reminder = None
                critical_reminder_count = 0
            
            # === LOW BATTERY LOGIC (≤ 30%, Unplugged, but not critical) ===
            elif battery_level <= LOW_BATTERY_THRESHOLD and not plugged and not critical_battery_active:
                if not low_battery_active:
                    # First low battery notification
                    low_battery_active = True
                    last_low_reminder = current_time
                    low_reminder_count = 0
                    logging.info(f"LOW BATTERY CONDITION STARTED - {battery_level}%")
                    notify_battery_level(battery_level, plugged, low_battery_sound, "Alert: Low Battery")
                
                elif current_time - last_low_reminder >= REMINDER_INTERVAL:
                    # Send reminder every 5 minutes
                    low_reminder_count += 1
                    last_low_reminder = current_time
                    logging.info(f"Low battery reminder #{low_reminder_count} - {battery_level}%")
                    notify_battery_level(battery_level, plugged, low_battery_sound, f"Reminder #{low_reminder_count}: Low Battery")
            
            elif low_battery_active and (battery_level > LOW_BATTERY_CLEAR or plugged):
                # Clear low battery state
                logging.info(f"Low battery condition CLEARED (Level: {battery_level}%, Plugged: {plugged})")
                low_battery_active = False
                last_low_reminder = None
                low_reminder_count = 0
            
            # === FULL BATTERY LOGIC (≥ 80%, Plugged) ===
            if battery_level >= FULL_BATTERY_THRESHOLD and plugged:
                if not full_battery_active:
                    # First full battery notification
                    full_battery_active = True
                    last_full_reminder = current_time
                    full_reminder_count = 0
                    logging.info(f"FULL BATTERY CONDITION STARTED - {battery_level}%")
                    notify_battery_level(battery_level, plugged, full_battery_sound, "Alert: Battery Full")
                
                elif current_time - last_full_reminder >= REMINDER_INTERVAL:
                    # Send reminder every 5 minutes
                    full_reminder_count += 1
                    last_full_reminder = current_time
                    logging.info(f"Full battery reminder #{full_reminder_count} - {battery_level}%")
                    notify_battery_level(battery_level, plugged, full_battery_sound, f"Reminder #{full_reminder_count}: Unplug Charger")
            
            elif full_battery_active and (battery_level < FULL_BATTERY_CLEAR or not plugged):
                # Clear full battery state
                logging.info(f"Full battery condition CLEARED (Level: {battery_level}%, Plugged: {plugged})")
                full_battery_active = False
                last_full_reminder = None
                full_reminder_count = 0
            
            # Sleep for configured interval
            time.sleep(CHECK_INTERVAL)
    
    except KeyboardInterrupt:
        logging.info("Script stopped by user (Ctrl+C)")
    except Exception as e:
        logging.error(f"Unexpected error in main loop: {e}", exc_info=True)
    finally:
        cleanup_lock_file()
        logging.info("Battery Notification Script Ended")
        logging.info("=" * 60)


if __name__ == "__main__":
    main()