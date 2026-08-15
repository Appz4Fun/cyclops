## 2024-03-24 - Optimize yEnc decoding bottleneck
**Learning:** Manual byte-by-byte iteration over `bytes` in Python is exceptionally slow because it incurs significant interpreter overhead for each byte.
**Action:** Use C-backed built-in methods like `bytes.translate()` combined with `bytes.find()` and `bytearray.extend()` to process slices of bytes. This can speed up decoding by a factor of 100x as demonstrated on 10MB payloads.
