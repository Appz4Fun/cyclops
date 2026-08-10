## 2026-08-10 - Built-in C functions for Byte Decoding
**Learning:** Python's manual iteration for decoding bytes is heavily CPU bound. Relying on C-backed functions like `bytes.find()` and `bytes.translate()` provides dramatic performance gains (e.g. ~19x speedup in yEnc decoding).
**Action:** Prioritize built-in C-optimized byte operations over Python while/for loops for parsing.
