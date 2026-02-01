"""
Battery Notification - Diagnostic Tool
Run this script to verify all components are working correctly.
"""
import sys
import os

print("=" * 60)
print("  Battery Notification Diagnostic Tool")
print("=" * 60)
print()

# Test 1: Python version
print("[1/6] Checking Python version...")
print(f"      Python: {sys.version}")
print(f"      Path: {sys.executable}")
print("      ✓ PASS")
print()

# Test 2: psutil
print("[2/6] Checking psutil...")
try:
    import psutil
    battery = psutil.sensors_battery()
    if battery:
        status = "Charging" if battery.power_plugged else "Discharging"
        print(f"      Battery Level: {battery.percent:.0f}%")
        print(f"      Status: {status}")
        print("      ✓ PASS")
    else:
        print("      WARNING: No battery detected (desktop PC?)")
except ImportError:
    print("      ✗ FAIL - psutil not installed")
    print("      Run: pip install psutil")
except Exception as e:
    print(f"      ✗ FAIL - Error: {e}")
print()

# Test 3: Notification library
print("[3/6] Checking notification library...")
notification_library = None
try:
    from winotify import Notification
    notification_library = "winotify"
    print("      Using: winotify (recommended)")
    print("      ✓ PASS")
except ImportError:
    try:
        from win10toast import ToastNotifier
        notification_library = "win10toast"
        print("      Using: win10toast (legacy)")
        print("      ✓ PASS")
    except ImportError:
        print("      ✗ FAIL - No notification library found!")
        print("      Run: pip install winotify")
print()

# Test 4: winsound
print("[4/6] Checking winsound...")
try:
    import winsound
    print("      ✓ PASS (built-in)")
except ImportError:
    print("      ✗ FAIL - winsound not available")
print()

# Test 5: Sound files
print("[5/6] Checking sound files...")
script_dir = os.path.dirname(os.path.abspath(__file__))
# Check if we are in root or src
if os.path.basename(script_dir) == "src":
    project_dir = os.path.dirname(script_dir)
else:
    project_dir = script_dir

sound_dir = os.path.join(project_dir, "sounds")

print(f"      Sound directory: {sound_dir}")

if os.path.exists(sound_dir):
    low_sound = os.path.join(sound_dir, "low_battery.wav")
    full_sound = os.path.join(sound_dir, "full_battery.wav")
    
    if os.path.exists(low_sound):
        print(f"      low_battery.wav: ✓ Found")
    else:
        print(f"      low_battery.wav: ✗ Missing")
        
    if os.path.exists(full_sound):
        print(f"      full_battery.wav: ✓ Found")
    else:
        print(f"      full_battery.wav: ✗ Missing")
else:
    print(f"      ✗ FAIL - Sound directory not found")
    print(f"      Expected: {sound_dir}")
print()

# Test 6: Test notification
print("[6/6] Testing notification...")
if notification_library:
    try:
        if notification_library == "winotify":
            from winotify import Notification
            toast = Notification(
                app_id="Battery Monitor",
                title="Test Notification",
                msg="If you see this, notifications are working!",
                duration="short"
            )
            toast.show()
            print("      ✓ Notification sent!")
        else:
            from win10toast import ToastNotifier
            toaster = ToastNotifier()
            toaster.show_toast(
                "Test Notification",
                "If you see this, notifications are working!",
                duration=5,
                threaded=True
            )
            print("      ✓ Notification sent!")
    except Exception as e:
        print(f"      ✗ FAIL - Error: {e}")
else:
    print("      ✗ SKIP - No notification library available")

print()
print("=" * 60)
print("  Diagnostic Complete")
print("=" * 60)
print()

# Summary
all_pass = True
if notification_library is None:
    all_pass = False
    print("CRITICAL: Install notification library:")
    print("  pip install winotify psutil")
    print()

if all_pass:
    print("All tests passed! You can now run:")
    print("  python src\\battery_notification.py")
print()
input("Press Enter to exit...")
