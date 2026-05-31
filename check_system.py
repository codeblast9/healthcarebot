import sys
import platform
import struct
import psutil
import numpy as np

print("=" * 60)
print("SYSTEM CONFIGURATION CHECK")
print("=" * 60)

# OS Info
print(f"\n1. OPERATING SYSTEM:")
print(f"   System: {platform.system()}")
print(f"   Release: {platform.release()}")
print(f"   Version: {platform.version()}")

# Python Info
print(f"\n2. PYTHON CONFIGURATION:")
print(f"   Version: {sys.version}")
print(f"   Executable: {sys.executable}")
print(f"   Architecture: {struct.calcsize('P') * 8}-bit")
print(f"   Platform: {sys.platform}")

# CPU Info
print(f"\n3. PROCESSOR:")
print(f"   Processor: {platform.processor()}")
print(f"   Machine: {platform.machine()}")

# Memory Info
print(f"\n4. MEMORY:")
vm = psutil.virtual_memory()
print(f"   Total RAM: {vm.total / (1024**3):.1f} GB")
print(f"   Available: {vm.available / (1024**3):.1f} GB")
print(f"   Used: {vm.used / (1024**3):.1f} GB")

# NumPy/onnxruntime compatibility
print(f"\n5. DEPENDENCIES:")
print(f"   NumPy: {np.__version__}")
try:
    import onnxruntime
    print(f"   onnxruntime: {onnxruntime.__version__}")
    print(f"   ✓ onnxruntime imported successfully")
except Exception as e:
    print(f"   ✗ onnxruntime import failed: {type(e).__name__}")

print("\n" + "=" * 60)
