## 2024-06-25 - Python yEnc Decoding Bottleneck
**Learning:** Manual byte-by-byte iteration in a pure Python `while` loop is a massive performance bottleneck, especially for CPU-bound tasks like yEnc decoding.
**Action:** When working with Python byte string processing, prioritize C-backed built-in methods like `bytes.translate()` and `bytes.find()` over manual loops. This pushes the logic down to the C layer and yields substantial performance improvements (e.g., >90% reduction in decoding time).
