## 2024-05-18 - Optimize yEnc Decoding in Python

**Learning:** Iterating byte-by-byte in Python is extremely slow compared to using built-in C-backed functions like `bytes.translate()` and `bytes.find()`. In standard implementations of yEnc decoding, manual iteration is a significant bottleneck.
**Action:** Use `bytes.find(b'=')` to locate escapes, and `bytes.translate(_YENC_TRANS_TABLE)` to bulk process unescaped segments. Ensure to use algebraic simplification `(char - 106) % 256` for escaped bytes.
