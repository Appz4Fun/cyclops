## 2026-07-29 - Optimize yEnc Decoding
**Learning:** Manual byte-by-byte iteration in Python is very slow. For processing byte strings with escapes, like yEnc decoding, prioritizing C-backed built-in methods like `bytes.translate()` and `bytes.find()` provides massive speedups (around 10x).
**Action:** Always prefer C-backed built-in string/bytes methods over manual loops when processing large text or binary data.
