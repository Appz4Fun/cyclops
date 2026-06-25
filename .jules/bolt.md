## 2024-06-25 - Optimize yEnc decoding via bytes.translate

**Learning:** Python's byte-by-byte iteration using a `while` loop is slow compared to C-backed functions like `bytes.translate()` and `bytes.find()`. Calculating `(byte - 42) % 256` in Python inside a loop is a performance bottleneck for intensive byte manipulations like yEnc decoding.
**Action:** When performing bulk byte transformations in Python, try to utilize `bytes.translate()` with a pre-computed translation table and use fast string search functions like `find()` rather than custom iterative algorithms.
