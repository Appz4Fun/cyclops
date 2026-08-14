## 2024-05-24 - yEnc decoding optimization
**Learning:** Python byte iteration is extremely slow for yEnc decoding.
**Action:** Use C-backed `bytes.translate()` and `bytes.find()` instead of manual iteration for ~10x speedup.
