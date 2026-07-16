## 2024-05-15 - [Python Byte String Optimization]
**Learning:** Python's manual iteration over byte strings is extremely slow compared to C-backed built-in methods. Using `bytes.translate` and `bytes.find` instead of manually iterating byte-by-byte for yEnc decoding yields a massive ~85% performance improvement.
**Action:** Always prioritize C-backed string/bytes operations (`translate`, `find`, `replace`) over manual loops when processing payloads in Python.
