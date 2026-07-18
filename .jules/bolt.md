## 2024-07-18 - Replacing manual byte loops with C-backed operations
**Learning:** Pure Python `while` loops iterating over bytes for decoding (like yEnc) are extremely slow due to Python's object overhead per byte.
**Action:** When manipulating byte sequences, algebraically simplify logic (e.g., `- 64 - 42` -> `- 106`) and delegate execution to C-backed built-in methods like `bytes.translate()` and `bytes.find()` instead of manual loops. Always pre-compute static structures like translation tables at the module level.
