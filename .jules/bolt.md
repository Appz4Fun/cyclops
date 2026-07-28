## 2024-05-18 - Optimize yEnc decoding
**Learning:** Python byte-by-byte iteration in a `while` loop is extremely slow. Using C-backed string/byte methods like `bytes.translate()` and `bytes.find()` is drastically faster.
**Action:** Always prefer built-in C-backed operations over manual iteration in Python for CPU-bound byte processing tasks.
