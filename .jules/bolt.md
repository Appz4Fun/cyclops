## 2024-05-15 - [yEnc Decoder Optimization]
**Learning:** Manual byte-by-byte iteration in `_decode_yenc_lines` is slow. Using C-backed built-in methods like `bytes.translate()` and `bytes.find()` is significantly faster.
**Action:** Optimize `_decode_yenc_lines` to use a module-level `_YENC_TRANS_TABLE` and `bytes.translate()` instead of a pure Python `while` loop over each byte, preserving type signature `-> bytes`.
