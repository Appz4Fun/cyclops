## 2024-06-25 - Python yEnc Decoding Bottleneck
**Learning:** Manual byte-by-byte iteration in Python for yEnc decoding is extremely slow due to bytecode execution overhead per byte.
**Action:** Use C-backed byte methods like `bytes.find()` and `bytearray.translate()` to process byte transformations in bulk for massive speedups (e.g., 8x improvement). Ensure to isolate shift transformations correctly (e.g., deferring modulo shifts to `.translate()`).
