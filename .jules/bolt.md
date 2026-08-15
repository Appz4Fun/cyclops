## 2024-11-20 - Fast yEnc Decoding
**Learning:** In Python byte string processing, byte-by-byte loops are significantly slower than built-in C-backed string methods. We can use bytes.find and bytes.translate combined with a precomputed module-level translation table to optimize the _decode_yenc_lines yEnc decoder to be nearly 10x faster.
**Action:** Use bytes.find, bytes.translate, and a precomputed table for decoding yEnc data, rather than iterating byte-by-byte in Python.
