## 2024-05-01 - Optimize yEnc Decode
**Learning:** Manual byte-by-byte iteration in Python is very slow. For yEnc decoding, using C-backed methods like `bytes.translate()` and `bytes.find()` provides massive performance gains (approx 10x). However, care must be taken to handle consecutive and dangling escapes efficiently without using `bytes.split()`.
**Action:** When working with byte streams, always evaluate if `bytes.translate` or `bytes.find` can replace manual loops.
