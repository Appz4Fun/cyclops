## 2024-07-23 - yEnc decoding optimization
**Learning:** Python's manual byte-by-byte iteration in a `while` loop is extremely slow for decoding yEnc payloads. Using `bytes.translate()` with a pre-computed translation table and `bytes.find()` for locating escape characters provides a massive speedup (~6x faster) by pushing the tight loops down into C code.
**Action:** Always prefer C-backed built-in methods like `bytes.translate()` and `bytes.find()` over manual byte iteration when processing binary data strings in Python.
