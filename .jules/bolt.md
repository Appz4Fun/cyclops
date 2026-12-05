## 2024-07-13 - [Optimize yEnc decoding with translate and find]
**Learning:** Byte-by-byte processing in Python is very slow compared to C-backed methods like `bytes.translate` and `bytes.find`.
**Action:** Prioritize built-in byte operations when processing binary data instead of manual iteration.
