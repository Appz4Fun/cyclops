## 2024-08-08 - Optimize yEnc Decoding Speed
**Learning:** yEnc decoding in Python is slow when iterating byte-by-byte. Using `bytes.translate()` and `bytes.find()` to process unescaped segments in C can yield an over 20x speedup since escapes are relatively rare.
**Action:** Use `bytes.translate()` with a pre-computed translation table and `bytes.find(b"=\")` to process byte arrays, explicitly casting the output back to `bytes`.
