## 2024-07-26 - Accelerate yEnc Decoding via bytes.translate()
**Learning:** Manual byte-by-byte iteration in Python is extremely slow for decoding byte strings. Using C-backed built-in methods like `bytes.translate()` and `bytes.find()` provides massive performance gains (e.g., >4x speedup).
**Action:** When parsing byte protocols, always prioritize C-backed operations over looping in Python, and precompute translation tables as module-level constants.
