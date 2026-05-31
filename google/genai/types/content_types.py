"""Minimal compatibility content_types module for langchain_google_genai.

Defines a couple of names (`FunctionDeclarationType`, `ToolDict`, etc.) that
older adapters expect to import from `google.genai.types.content_types`.
These are lightweight aliases to the runtime `google.genai.types` module.
"""
from typing import Any, Dict, List, Mapping, TypedDict
import importlib

_types = importlib.import_module("google.genai.types")

# If the real SDK exposes specific classes, prefer those; otherwise provide
# reasonable typing aliases to keep the importing packages happy.
try:
    FunctionDeclarationType = getattr(_types, "FunctionDeclarationType")
except AttributeError:
    FunctionDeclarationType = Dict[str, Any]

try:
    ToolDict = getattr(_types, "ToolDict")
except AttributeError:
    ToolDict = Dict[str, Any]

try:
    Tool = getattr(_types, "Tool")
except AttributeError:
    # Fallback simple TypedDict for a tool shape
    class Tool(TypedDict, total=False):
        name: str
        description: str
        parameters: Dict[str, Any]

__all__ = ["FunctionDeclarationType", "ToolDict", "Tool"]
