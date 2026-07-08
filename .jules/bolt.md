## 2024-05-24 - Optimize yEnc Decoding Loop
**Learning:** Manual byte-by-byte iteration over long sequences (like yEnc bodies) is a severe performance bottleneck in Python.
**Action:** Use C-backed built-in methods like `bytes.translate()` and `bytes.find()` instead. Define translation tables as module-level constants to avoid recreation overhead. This dramatically speeds up processing.
