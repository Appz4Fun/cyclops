## 2024-05-01 - [yEnc Decode Optimization]
**Learning:** Python byte-by-byte iteration is extremely slow compared to C-backed functions like `bytes.translate()`. For yEnc decoding, using `translate` with `find` for escape sequences is much faster.
**Action:** Use `bytes.translate()` and `bytes.find()` instead of manual loops for byte processing. Pre-calculate translation tables as module constants.
