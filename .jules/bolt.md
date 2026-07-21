## 2024-05-23 - Python byte string optimization
**Learning:** Manual byte-by-byte iteration in Python is very slow compared to C-backed built-in methods like `bytes.translate()` and `bytes.find()`. Using a module-level constant translation table for yEnc decoding avoids recreation overhead. Escapes calculation `(char - 64 - 42) % 256` simplifies to `(char - 106) % 256`.
**Action:** Use `bytes.translate()` and `bytes.find()` for heavy byte processing loops in Python instead of iterating byte-by-byte.
