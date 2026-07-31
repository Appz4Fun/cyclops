## 2024-05-24 - Optimize yEnc decoding
**Learning:** Python byte-by-byte iteration is extremely slow. Using C-backed `bytes.translate` and `bytes.find` yields a ~4x speedup for yEnc decoding.
**Action:** Prioritize built-in C-backed string/byte methods over manual iteration.
