## 2024-10-24 - yEnc Decoding Performance
**Learning:** Python's `bytearray` byte-by-byte iteration is extremely slow for decoding yEnc due to interpreter overhead on every byte.
**Action:** Use C-backed functions like `bytes.translate()` and `bytes.find()` with a module-level translation table to process bytes in chunks, providing ~10x speedup for byte string processing.
