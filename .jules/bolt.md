## 2026-08-04 - [yEnc Decoder Optimization]
**Learning:** In Python, pure byte-by-byte loops are a significant performance bottleneck. C-backed operations like `bytes.translate` and `bytes.find` are much faster for decoding yEnc data.
**Action:** Prioritize built-in C-backed string/byte methods over manual iteration in Python for performance-critical parsing.
