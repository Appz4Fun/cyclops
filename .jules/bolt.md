## 2024-07-16 - Optimize yEnc decoding

**Learning:** Python's byte-by-byte iteration is extremely slow. For byte manipulation, using C-backed methods like `bytes.translate` and `bytes.find` provides massive speedups. For yEnc, since escapes happen on `61`, we can do chunked translation between escapes.
**Action:** Always prefer C-backed string/bytes operations over Python `for` loops for large text/byte transformations.
