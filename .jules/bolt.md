## 2026-08-07 - yEnc Decoding Optimization
**Learning:** Built-in C-backed string/bytes functions like bytes.translate and bytes.find are significantly faster than Python-level loops for byte manipulations.
**Action:** Prioritize built-in C-backed functions over manual iteration for hot loops in parsing.
