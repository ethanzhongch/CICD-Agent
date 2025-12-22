"""
Exports prompt templates from various sub-modules.
This allows users to import them directly from the package.
Example: from src.cicd_assistant.prompts import RELEASE_TASK_TEMPLATE
"""

from .release import RELEASE_TASK_TEMPLATE

__all__ = ["RELEASE_TASK_TEMPLATE"]
