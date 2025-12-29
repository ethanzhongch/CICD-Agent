import os
import subprocess
import glob
import shutil
from langchain_core.tools import tool


@tool
def run_real_build(project_root: str, output_dir: str, branch_name: str, build_variant: str = "debug") -> str:
    """
    Executes a REAL Gradle build and renames the artifact based on the branch name.
    It intelligently locates the generated APK (compatible with Standard Android and KMP projects).

    Args:
        project_root: The absolute path to the Android/KMP project root (containing gradlew).
        output_dir: The target directory to store the final artifact.
        branch_name: The current git branch name (used for naming the APK).
        build_variant: 'debug' or 'release' (default: 'debug').
    """
    print(f"\n🔨 [Real Tool] Starting Gradle Build in: {project_root}")
    print(f"👉 Branch: {branch_name} | Variant: {build_variant}")

    # 1. Ensure output directory exists
    if not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            return f"ERROR: Could not create output directory {output_dir}: {e}"

    # 2. Validate Project Path
    if not os.path.exists(project_root):
        return f"ERROR: Project path not found: {project_root}"

    # 3. Determine Gradle Executable (Windows vs Unix)
    is_windows = os.name == 'nt'
    gradle_exec = "gradlew.bat" if is_windows else "./gradlew"
    gradle_path = os.path.join(project_root, gradle_exec)

    if not os.path.exists(gradle_path):
        return f"ERROR: Gradle wrapper not found at {gradle_path}"

    # Ensure executable permissions on Unix-like systems
    if not is_windows:
        os.chmod(gradle_path, 0o755)

    task_name = f"assemble{build_variant.capitalize()}"

    try:
        # 4. Execute Gradle Build
        print(f"👉 Running: {gradle_exec} {task_name} ... (This may take a few minutes)")

        subprocess.run(
            [gradle_path, task_name],
            cwd=project_root,
            check=True,
            capture_output=True,  # Capture logs to prevent console flooding
            text=True
        )
        print("✅ Gradle Build Successful!")

        # 5. [SMART SEARCH] Locate the APK
        # We search for the pattern: root/*/build/outputs/apk/variant/*.apk
        # This covers:
        # - Standard: app/build/...
        # - KMP: androidApp/build/... or composeApp/build/...
        print("🔎 Searching for generated APK...")

        search_pattern = os.path.join(project_root, "*", "build", "outputs", "apk", build_variant, "*.apk")
        found_apks = glob.glob(search_pattern)

        # Fallback: Recursive search if the standard pattern fails
        if not found_apks:
            search_pattern_recursive = os.path.join(project_root, "**", "build", "outputs", "apk", build_variant,
                                                    "*.apk")
            found_apks = glob.glob(search_pattern_recursive, recursive=True)

        if not found_apks:
            return f"Build Success, but NO APK found matching pattern: {search_pattern}"

        # Get the most recently created APK to avoid stale artifacts
        latest_apk = max(found_apks, key=os.path.getmtime)
        print(f"🎉 Found APK at: {latest_apk}")

        # 6. Rename and Move Artifact
        # Sanitize branch name (replace '/' with '_') to avoid path errors
        # e.g., "release/v1.0.1" -> "release_v1.0.1"
        clean_branch = branch_name.replace("/", "_").replace("\\", "_").replace(" ", "")

        # Name Format: {Branch}-{Variant}.apk
        # Example: release_v1.0.1-debug.apk
        new_filename = f"{clean_branch}-{build_variant}.apk"

        target_path = os.path.join(output_dir, new_filename)

        print(f"📦 Renaming & Moving to: {target_path}")
        shutil.copy2(latest_apk, target_path)

        return f"SUCCESS. New APK built and saved to: {target_path}"

    except subprocess.CalledProcessError as e:
        # Return the last 20 lines of the Gradle error log for analysis
        error_log = "\n".join(e.stderr.splitlines()[-20:])
        return f"BUILD FAILED:\n{error_log}"
    except Exception as e:
        return f"SYSTEM ERROR: {str(e)}"


# ==========================================
# 🧪 UNIT TEST (Run this file directly)
# ==========================================
if __name__ == "__main__":
    # ⚠️ [IMPORTANT] Replace this with your LOCAL project path for testing
    test_project_root = "/Users/ethan/Desktop/Github/eChat"
    test_branch = "release/v1.0.1"

    # Calculate output directory relative to this file
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_output_dir = os.path.join(current_dir, "../../../src/fixtures")

    if not os.path.exists(test_project_root):
        print(f"❌ Error: Path not found: {test_project_root}")
        exit(1)

    print(f"--- 🟢 STARTING BUILD TEST ---")
    print(f"Project: {test_project_root}")
    print(f"Output: {test_output_dir}")

    try:
        # Use .invoke() because it is a LangChain StructuredTool
        result = run_real_build.invoke({
            "project_root": test_project_root,
            "output_dir": test_output_dir,
            "branch_name": test_branch,
            "build_variant": "debug"
        })
        print("\n--- 🏁 TEST RESULT ---")
        print(result)
    except Exception as e:
        print(f"\n❌ Test Failed: {e}")
