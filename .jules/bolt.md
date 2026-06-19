## 2024-05-24 - Optimize yEnc Decoding via C-backed Methods

**Learning:** Python's standard `while` loop byte-by-byte iteration is extremely slow for decoding large byte strings (like yEnc blobs).

**Action:** Replaced the `while` loop with a combination of `bytes.find()` and `bytes.translate()` which executes in C and provided a ~19x speedup on benchmarks. Used `(char - 106) % 256` to cleanly simplify standard yEnc decode algebra (`char - 64 - 42`). Remembered to remove `__pycache__` before git commit to prevent bloat.