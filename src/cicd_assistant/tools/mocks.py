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
    if random.random() > 0.1:
        return "SUCCESS: No fatal crashes found. Crash free rate is 99.98%."
    else:
        return "FAILED: Found 3 Critical crashes (NPE at LoginActivity)."


@tool
def run_performance_test(package: str) -> str:
    """
    Mock: Runs performance analysis (FPS, Memory, CPU) using tools like PerfDog.
    """
    print(f"\n⚡ [Mock] Running performance test for package: {package}...")
    time.sleep(1.5)
    return "SUCCESS: Avg FPS 58.5, Peak Memory 240MB, No leaks detected."


@tool
def build_apk(branch: str) -> str:
    """
    Mock: Triggers the build system (Gradle/Fastlane) to generate the APK.
    """
    print(f"\n🔨 [Mock] Starting build for branch: {branch}...")
    time.sleep(2)  # Simulate build time
    return f"SUCCESS: Build complete. APK path: ./build/outputs/{branch}_release.apk"


@tool
def run_audit(apk_path: str) -> str:
    """
    Mock: Runs compliance and security audits (e.g., MobSF, Size Check).
    """
    print(f"\n🛡️ [Mock] Scanning APK for security vulnerabilities: {apk_path}...")
    time.sleep(1)
    return "SUCCESS: No high-risk vulnerabilities found. Size increase +1.2MB (within limit)."