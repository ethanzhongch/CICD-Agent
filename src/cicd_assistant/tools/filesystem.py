import os
from langchain_core.tools import tool


@tool
def write_report_to_file(filename: str, content: str) -> str:
    """
    Writes content to a file in the local file system.
    Useful for saving build reports, logs, or audit summaries.

    Args:
        filename: The name of the file (e.g., "release_report.md").
        content: The text content to write.
    """
    print(f"\n💾 [Real Tool] Writing file: {filename}")

    try:
        # Ensure we write to a specific output directory to keep things clean
        output_dir = "outputs"
        os.makedirs(output_dir, exist_ok=True)

        full_path = os.path.join(output_dir, filename)

        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

        return f"SUCCESS: File saved to {full_path}"
    except Exception as e:
        return f"FAILED: Could not write file. Error: {str(e)}"