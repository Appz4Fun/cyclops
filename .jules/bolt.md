## 2024-08-01 - Optimizing yEnc byte processing
**Learning:** Manual byte-by-byte iteration in Python is very slow for decoding algorithms like yEnc, causing significant bottlenecks.
**Action:** Use C-backed built-in methods like `bytes.translate()` and `bytes.find()` over manual iteration to achieve substantial performance gains for string/bytes processing.
