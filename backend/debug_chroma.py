#!/usr/bin/env python
"""Debug Chroma initialization hang."""
import sys
import time
sys.path.insert(0, 'd:\\Healthcare_bot\\backend')

print("Step 1: Import modules...")
from app.embeddings import get_embeddings
from app.config import settings
print(f"  Embeddings function: {get_embeddings}")
print(f"  Settings: CHROMA_PERSIST_DIR={settings.CHROMA_PERSIST_DIR}, COLLECTION_NAME={settings.COLLECTION_NAME}")

print("\nStep 2: Initialize embeddings...")
start = time.time()
embeddings = get_embeddings()
print(f"  Embeddings loaded in {time.time() - start:.2f}s: {type(embeddings)}")

print("\nStep 3: Import Chroma...")
from langchain_chroma import Chroma
print(f"  Chroma imported: {Chroma}")

print("\nStep 4: Create Chroma instance (this may hang)...")
print(f"  persist_dir: {settings.CHROMA_PERSIST_DIR}")
print(f"  collection_name: {settings.COLLECTION_NAME}")
print(f"  embedding_function: {type(embeddings)}")

start = time.time()
try:
    print("  Calling Chroma()...")
    vs = Chroma(
        collection_name=settings.COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=settings.CHROMA_PERSIST_DIR,
    )
    elapsed = time.time() - start
    print(f"  ✓ Chroma initialized in {elapsed:.2f}s")
    print(f"  Chroma instance: {vs}")
except Exception as e:
    elapsed = time.time() - start
    print(f"  ✗ Failed after {elapsed:.2f}s: {e}")
    import traceback
    traceback.print_exc()

print("\nStep 5: Create retriever...")
try:
    retriever = vs.as_retriever(search_kwargs={"k": 3})
    print(f"  ✓ Retriever created: {retriever}")
except Exception as e:
    print(f"  ✗ Failed: {e}")
    import traceback
    traceback.print_exc()

print("\nDone!")
