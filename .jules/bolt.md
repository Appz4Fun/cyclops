## 2024-07-17 - Optimize yEnc decoding with C-backed built-ins
**Learning:** Manual byte-by-byte iteration in Python is very slow compared to C-backed built-ins. For byte string processing like yEnc decoding, using `bytes.translate()` and `bytes.find()` provides massive performance gains. Also, the yEnc escape calculation `(char - 64 - 42) % 256` simplifies to `(char - 106) % 256`.
**Action:** Always prioritize `bytes.translate()`, `bytes.find()`, and module-level translation tables when processing byte strings in Python.
