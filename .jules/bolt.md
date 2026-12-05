## 2024-05-24 - [yEnc Decode Loop Optimization]
**Learning:** Manual byte-by-byte processing in Python for yEnc decoding is a massive bottleneck. The standard `(byte - 64 - 42) % 256` simplifies to `(byte - 106) % 256`, and C-backed methods like `bytes.translate()` and `bytes.find()` provide significant speedups.
**Action:** Always prefer C-backed built-ins like `translate()` and `find()` over manual iteration when processing byte strings in Python.
