import os
import json
import logging
from langchain_core.tools import tool
from androguard.core.apk import APK

# ---------------------------------------------------------
# Log Suppression Configuration
# ---------------------------------------------------------
# Androguard uses 'loguru' for logging, which bypasses the standard
# Python logging module. We must explicitly disable it to prevent
# verbose debug logs from cluttering the agent's output.
try:
    from loguru import logger
    logger.disable("androguard")
except ImportError:
    # If loguru is not installed (though androguard usually installs it),
    # we fail silently.
    pass

# Fallback: Disable standard logging for androguard just in case.
logging.getLogger("androguard").setLevel(logging.CRITICAL)

# List of high-risk permissions that require attention if detected
DANGEROUS_PERMISSIONS = [
    "android.permission.READ_SMS",
    "android.permission.SEND_SMS",
    "android.permission.READ_CONTACTS",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.RECORD_AUDIO",
    "android.permission.CAMERA",
    "android.permission.SYSTEM_ALERT_WINDOW"
]


@tool
def run_real_audit(apk_path: str) -> str:
    """
    Real Implementation: Static Analysis of the APK file using Androguard.

    It performs the following checks:
    1. File Size calculation
    2. Manifest Extraction (Package, Version, SDK levels)
    3. Permission Audit (Highlights dangerous permissions)
    4. Signature Verification (Checks if signed with a Debug Key)

    Args:
        apk_path: Absolute path to the APK file.
    """
    print(f"\n🛡️ [Real Tool] Starting Static Analysis on: {apk_path}...")

    # 1. Validate file existence
    if not os.path.exists(apk_path):
        return json.dumps({
            "status": "ERROR",
            "message": f"APK file not found at: {apk_path}"
        })

    try:
        # 2. Calculate file size (MB)
        file_size_bytes = os.path.getsize(apk_path)
        file_size_mb = round(file_size_bytes / (1024 * 1024), 2)

        # 3. Initialize Androguard analysis
        # Note: This might take a few seconds for larger APKs
        apk = APK(apk_path)

        # Extract basic metadata
        package_name = apk.get_package()
        version_name = apk.get_androidversion_name()
        min_sdk = apk.get_min_sdk_version()
        target_sdk = apk.get_target_sdk_version()

        # Extract all requested permissions
        permissions = apk.get_permissions()

        # 4. Permission Scan: Detect high-risk permissions
        found_risks = []
        for perm in permissions:
            # Check if the permission is in our dangerous list
            if perm in DANGEROUS_PERMISSIONS:
                found_risks.append(perm)

        # 5. Signature Scan: Check for Debug Certificate
        # A release build should NEVER be signed with the default Android Debug key
        is_debug_signed = False
        cert_issuer = "Unknown"

        try:
            certs = apk.get_certificates()
            if certs:
                # Get the issuer of the first certificate
                cert = certs[0]
                cert_issuer = cert.issuer.human_friendly

                # Check for common debug key indicators
                if "Android Debug" in cert_issuer or "O=Android" in cert_issuer:
                    is_debug_signed = True
        except Exception as e:
            print(f"⚠️ Warning: Could not parse certificates: {e}")

        # 6. Generate Audit Conclusion
        status = "PASSED"
        audit_messages = []

        # Logic for determining status
        if found_risks:
            status = "WARNING"
            audit_messages.append(f"Detected {len(found_risks)} High-Risk Permissions.")

        if is_debug_signed:
            status = "FAILED"  # Critical failure for a release candidate
            audit_messages.append("CRITICAL: APK is signed with a DEBUG key.")

        if not audit_messages:
            audit_messages.append("Clean. No high-risk issues found.")

        # 7. Construct structured JSON output
        result = {
            "status": "SUCCESS",
            "audit_verdict": status,
            "file_info": {
                "size": f"{file_size_mb} MB",
                "package": package_name,
                "version": version_name,
                "target_sdk": target_sdk
            },
            "security_analysis": {
                "high_risk_permissions": found_risks,
                "signature_issuer": cert_issuer,
                "is_debug_build": is_debug_signed
            },
            "summary": " | ".join(audit_messages)
        }

        print(f"✅ Audit Complete. Verdict: {status}")
        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({
            "status": "ERROR",
            "message": f"Static Analysis Failed: {str(e)}"
        })
