## 2024-07-15 - [yEnc Decoding Bottleneck]
**Learning:** Pure Python byte-by-byte iteration for parsing yEnc strings is a massive bottleneck.
**Action:** Use C-backed `bytes.translate()` and `bytes.find()` instead to bypass the Python VM loop, achieving significant speedups (~7x) for yEnc or byte string processing.
