## 2024-06-19 - Optimize yEnc decoding
**Learning:** Manual byte-by-byte iteration for yEnc decoding in Python is very slow due to bytecode evaluation overhead. Replacing it with C-backed built-in methods like `bytes.translate()` and `bytes.find()` provides roughly a 3-4x speedup, but requires careful handling of escaped bytes across line boundaries.
**Action:** When doing bulk byte transformations in Python, heavily favor `bytes.translate()` and `bytes.find()` instead of custom `while` loops iterating over characters. Ensure dangling escapes at segment boundaries are checked correctly.
