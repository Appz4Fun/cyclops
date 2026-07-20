## 2024-05-25 - Python Byte Iteration vs C-Backed Builtins
**Learning:** Manual byte-by-byte iteration in Python for yEnc decoding is extremely slow compared to using C-backed methods like `bytes.translate()` and `bytes.find()`. Replacing the manual loop with `find` and `translate` yielded an order of magnitude (~10x) speedup.
**Action:** Prioritize `bytes.translate()`, `bytes.find()`, and other built-in string/byte manipulation methods over manual iteration when optimizing Python processing of byte sequences.
