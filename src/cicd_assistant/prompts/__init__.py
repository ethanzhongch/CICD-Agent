"""
Exports prompt templates and builder functions.
This allows users to import them directly from the package.

Example:
from src.cicd_assistant.prompts import build_release_prompt
"""

# Import from the release.py module located in the same directory
from .release import RELEASE_TASK_TEMPLATE, build_release_prompt

# Define the public API exported when using 'from ... import *'
__all__ = ["RELEASE_TASK_TEMPLATE", "build_release_prompt"]