from langchain_core.tools import tool
import time
import random


@tool
def check_crashes(version: str) -> str:
    """
    Mock: Checks crash reporting platforms (e.g., Bugly/Sentry) for fatal issues.
    Input the version number, returns the check result.
    """
    print(f"\n🔍 [Mock] Checking crash records for version {version}...")
    time.sleep(1)  # Simulate network latency

    # Simulation: 90% chance of success, 10% chance of failure
    # You can adjust this threshold or remove the randomness for deterministic demos
    if random.random() > 0.1:
        return "SUCCESS: No fatal crashes found. Crash free rate is 99.98%."
    else:
        return "FAILED: Found 3 Critical crashes (NPE at LoginActivity)."


@tool
def build_apk(version: str) -> str:
    """
    Mock: Triggers the build system (Gradle/Fastlane) to generate the APK.

    Args:
        version: The version number (e.g., '1.0.1') to name the artifact.
    """
    print(f"\n🔨 [Mock] Starting build for version: {version}...")
    time.sleep(2)  # Simulate build time

    # 🔗 LINK THE LOGIC:
    # We construct the path to match the actual file in your src/fixtures directory.
    # This creates a logical consistency in the Agent's reasoning.
    # The agent will "think" it built the file that it is about to test.
    apk_filename = f"app-v{version}.apk"
    apk_path = f"src/fixtures/{apk_filename}"

    return f"SUCCESS: Build complete. Artifact available at: {apk_path}"


@tool
def run_audit(apk_path: str) -> str:
    """
    Mock: Runs compliance and security audits (e.g., MobSF, Size Check).
    """
    print(f"\n🛡️ [Mock] Scanning APK for security vulnerabilities: {apk_path}...")
    time.sleep(1)
    return "SUCCESS: No high-risk vulnerabilities found. Size increase +1.2MB (within limit)."
