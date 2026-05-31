"""Compatibility shim: expose `google.genai.types` as a package.

This file forwards attribute access to the installed single-file
`google.genai.types` module so imports like
`from google.genai.types.content_types import ...` succeed.
"""
from importlib import import_module
from types import ModuleType
import sys

# Import the real types module (google.genai.types)
_real_types = import_module("google.genai.types")

# Inject the real module into this package as `google.genai.types`
sys.modules.setdefault("google.genai.types", _real_types)

# Re-export commonly expected attributes (fallback to module dict)
globals().update({k: getattr(_real_types, k) for k in dir(_real_types) if not k.startswith("__")})
