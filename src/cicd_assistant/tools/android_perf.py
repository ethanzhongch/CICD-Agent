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
        devices_check = subprocess.run([adb_path, "devices"], capture_output=True, text=True)
        if devices_check.stdout.strip().endswith("List of devices attached"):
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
            # '-r' for reinstall, '-t' for test-only APKs
            install_res = subprocess.run([adb_path, "install", "-r", "-t", abs_apk_path], capture_output=True,
                                         text=True)

            if install_res.returncode != 0:
                return json.dumps({
                    "status": "FAILED",
                    "message": f"Installation failed: {install_res.stderr}"
                })
            print("✅ Installation complete.")

        # 3. Launch the App (Strictly using am start)
        if not main_activity:
            return json.dumps({
                "status": "FAILED",
                "message": "main_activity is required to launch the app."
            })

        print(f"🚀 [Real Tool] Launching activity: {package_name}/{main_activity}...")
        component = f"{package_name}/{main_activity}"
        subprocess.run(
            [adb_path, "shell", "am", "start", "-n", component],
            capture_output=True, text=True
        )

        # Wait for app initialization (Cold Start)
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