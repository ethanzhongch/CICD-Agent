import subprocess
import re
import json
import shutil
import os
import time
from langchain_core.tools import tool


def get_adb_path() -> str:
    """Automatically find the path to the adb executable."""
    return shutil.which("adb") or "adb"


@tool
def run_real_performance_test(package_name: str, apk_path: str = None, main_activity: str = None) -> str:
    """
    Real Implementation: Automated Android Performance Test using 'am start'.

    1. (Optional) Installs the APK if 'apk_path' is provided.
    2. Launches the specific activity defined by 'main_activity'.
    3. Measures memory usage (PSS) using ADB.

    Args:
        package_name: The Android package name (e.g., 'com.ethan.easy').
        apk_path: (Optional) Path to the APK file.
        main_activity: (Required for launch) The main activity name (e.g., '.MainActivity').
    """
    print(f"\n📱 [Real Tool] Starting performance test for package: {package_name}...")

    adb_path = get_adb_path()
    if not shutil.which("adb"):
        return json.dumps({
            "status": "ERROR",
            "message": "ADB not found in PATH. Please install Android Platform Tools."
        })

    try:
        # 1. Check for connected devices
        # Modified: Checking line count is more robust than checking 'endswith'
        devices_check = subprocess.run([adb_path, "devices"], capture_output=True, text=True)
        output_lines = devices_check.stdout.strip().splitlines()

        # If there is only 1 line (the header "List of devices attached"), no device is connected
        if len(output_lines) <= 1:
            return json.dumps({
                "status": "ERROR",
                "message": "No Android device/emulator connected."
            })

        # 2. Install APK (If path is provided)
        if apk_path:
            # Resolve absolute path to ensure ADB can find it
            abs_apk_path = os.path.abspath(apk_path)

            if not os.path.exists(abs_apk_path):
                return json.dumps({"status": "ERROR", "message": f"APK file not found at: {abs_apk_path}"})

            print(f"📦 [Real Tool] Installing APK from {abs_apk_path}...")

            # Added '-g': Grant all runtime permissions to prevent popups
            # '-r': Reinstall, '-t': Allow test packages
            install_res = subprocess.run(
                [adb_path, "install", "-r", "-t", "-g", abs_apk_path],
                capture_output=True,
                text=True
            )

            if install_res.returncode != 0:
                return json.dumps({
                    "status": "FAILED",
                    "message": f"Installation failed: {install_res.stderr}"
                })
            print("✅ Installation complete.")

        # 3. Launch the App
        if not main_activity:
            return json.dumps({
                "status": "FAILED",
                "message": "main_activity is required to launch the app."
            })

        print(f"🚀 [Real Tool] Launching activity: {package_name}/{main_activity}...")

        # [NEW] Force Stop: Ensure a cold start to clear cache/state
        subprocess.run([adb_path, "shell", "am", "force-stop", package_name], capture_output=True)
        time.sleep(1)  # Short pause after kill

        component = f"{package_name}/{main_activity}"

        # Added '-W': Wait for the launch to complete
        subprocess.run(
            [adb_path, "shell", "am", "start", "-W", "-n", component],
            capture_output=True, text=True
        )

        # Wait for app initialization (Warm up time)
        time.sleep(5)

        # 4. Measure Memory (dumpsys meminfo)
        cmd = [adb_path, "shell", "dumpsys", "meminfo", package_name]
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            return json.dumps({
                "status": "FAILED",
                "message": f"ADB Error (App not running?): {result.stderr}"
            })

        # 5. Parse output for TOTAL PSS
        match = re.search(r"TOTAL\s+(\d+)", result.stdout)

        if match:
            total_kb = int(match.group(1))
            total_mb = round(total_kb / 1024, 2)

            return json.dumps({
                "status": "SUCCESS",
                "package": package_name,
                "metric": "Memory Usage (PSS)",
                "value": f"{total_mb} MB",
                "source": "Real Device (ADB)"
            })
        else:
            return json.dumps({
                "status": "FAILED",
                "message": "Could not parse memory data. Ensure the App is running."
            })

    except Exception as e:
        return json.dumps({"status": "ERROR", "message": f"Exception: {str(e)}"})


# ==========================================
# 🧪 UNIT TEST (Run this file directly)
# ==========================================
if __name__ == "__main__":
    # ⚠️ UPDATE THIS: Your actual package and activity
    test_package = "com.ethan.easy"
    test_activity = ".MainActivity"

    # Logic to automatically find an APK in fixtures for testing
    current_dir = os.path.dirname(os.path.abspath(__file__))
    fixtures_dir = os.path.join(current_dir, "../../../src/fixtures")

    apk_files = []
    if os.path.exists(fixtures_dir):
        import glob

        apk_files = glob.glob(os.path.join(fixtures_dir, "*.apk"))

    # Use the first APK found, or None if folder is empty
    test_apk_path = apk_files[0] if apk_files else None

    print("--- 🟢 STARTING ADB PERF TEST ---")
    print(f"Target: {test_package}")
    print(f"APK: {test_apk_path}")

    try:
        # Use .invoke() because it is a LangChain Tool
        output = run_real_performance_test.invoke({
            "package_name": test_package,
            "main_activity": test_activity,
            "apk_path": test_apk_path
        })

        print("\n--- 🏁 RESULT JSON ---")
        parsed = json.loads(output)
        print(json.dumps(parsed, indent=4))

    except Exception as e:
        print(f"❌ Test Failed: {e}")