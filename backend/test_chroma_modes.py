#!/usr/bin/env python
"""Test Chroma with different initialization modes."""
import sys
sys.path.insert(0, 'd:\\Healthcare_bot\\backend')

print("=== Testing Chroma Initialization Modes ===\n")

print("Test 1: In-memory Chroma (no embeddings, no persistence)...")
try:
    from langchain_chroma import Chroma
    vs1 = Chroma(collection_name="test1")
    print("  ✓ Success: In-memory Chroma created\n")
except Exception as e:
    print(f"  ✗ Failed: {e}\n")

print("Test 2: In-memory Chroma with HuggingFace embeddings...")
try:
    from app.embeddings import get_embeddings
    embeddings = get_embeddings()
    print("  Embeddings loaded")
    vs2 = Chroma(collection_name="test2", embedding_function=embeddings)
    print("  ✓ Success: In-memory Chroma with embeddings created\n")
except Exception as e:
    print(f"  ✗ Failed: {e}\n")

print("Test 3: Chroma with persistence (no embeddings)...")
try:
    vs3 = Chroma(
        collection_name="test3",
        persist_directory="./vector_store_test"
    )
    print("  ✓ Success: Persistent Chroma created\n")
except Exception as e:
    print(f"  ✗ Failed: {e}\n")

print("Test 4: Chroma with persistence AND embeddings (THIS IS THE HANG CASE)...")
print("  (Will timeout in 30 seconds if it hangs)")
import threading
def chroma_init():
    try:
        from app.embeddings import get_embeddings
        embeddings = get_embeddings()
        vs4 = Chroma(
            collection_name="test4",
            embedding_function=embeddings,
            persist_directory="./vector_store_test2"
        )
        print("  ✓ Success!")
    except Exception as e:
        print(f"  ✗ Failed: {e}")

thread = threading.Thread(target=chroma_init, daemon=True)
thread.start()
thread.join(timeout=30)
if thread.is_alive():
    print("  ✗ TIMEOUT: Chroma initialization hangs with persistence + embeddings")

print("\nDone!")
