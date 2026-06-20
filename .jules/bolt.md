## 2024-06-20 - yEnc Decoding Performance
**Learning:** Python byte-by-byte iteration for yEnc decoding is extremely slow. Using C-backed `bytes.translate()` and `bytes.find()` instead of a `while` loop yields ~12x speedup. Escapes should be processed per line with `b"="` rather than trying to join lines. Escaped bytes `(char - 64 - 42) % 256` simplify algebraically to `(char - 106) % 256`.
**Action:** When doing bulk byte manipulation in Python, always try to use built-in C-backed `bytes` methods like `translate`, `find`, or `replace` rather than python-level loops.
