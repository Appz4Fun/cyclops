## 2024-07-08 - Optimize yEnc decoding using C-backed operations
**Learning:** Python byte-by-byte iteration is significantly slower than using built-in methods like `bytes.translate()` and `bytes.find()`.
**Action:** When dealing with byte manipulation and transformations, always consider using translation tables and `bytes.translate()` for high performance, explicitly casting bytearray back to bytes if required by the function signature.
