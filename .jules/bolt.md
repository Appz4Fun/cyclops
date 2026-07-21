## 2024-05-14 - Optimize yEnc decoding with bytes methods
**Learning:** Using C-backed built-in methods like `bytes.translate()` and `bytes.find()` over manual byte-by-byte iteration significantly improves performance for byte string processing.
**Action:** Prioritize `bytes` built-in methods over Python-level loops for byte string manipulation.
