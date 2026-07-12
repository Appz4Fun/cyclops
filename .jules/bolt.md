## 2024-05-18 - [Optimize yEnc decoding with translate and find]
**Learning:** C-backed string methods like `bytes.translate()` and `bytes.find()` are much faster than manual byte-by-byte iteration for processing byte strings in Python. Using pre-calculated translation tables (`_YENC_TRANS_TABLE`) avoids overhead on every call.
**Action:** Prioritize built-in C-backed methods over manual loops for performance-critical byte string processing.
