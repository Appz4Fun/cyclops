## 2024-05-24 - yEnc decoding optimization
**Learning:** Using C-backed `bytearray.translate` and `bytes.find` drastically outperforms manual byte-by-byte iteration for yEnc decoding.
**Action:** Use `translate` with precomputed translation tables for high-performance byte manipulation in Python.
