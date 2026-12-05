## 2024-05-24 - Speed up yEnc decoding with bytes.translate
**Learning:** Manual byte-by-byte iteration is slow in Python. Using C-backed built-in methods like `bytes.translate()` and `bytes.find()` can significantly speed up yEnc decoding (e.g., from ~0.9s to ~0.2s for large chunks of data). The core yEnc algebraic formulas `(char - 42) % 256` and `(char - 106) % 256` can be precomputed into translation tables.
**Action:** When performing byte-level data manipulation and extraction, prioritize standard C-backed operations instead of manual `for/while` loops.
