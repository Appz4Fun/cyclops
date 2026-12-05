## 2024-05-18 - Fast yEnc Decoding in Python
**Learning:** Manual byte-by-byte iteration for yEnc decoding in Python is a severe bottleneck. The C-backed `bytes.translate` combined with `bytes.find` handles the offset math and escape sequence searching dramatically faster (20x+ speedup) than Python-level loops.
**Action:** When working with large byte arrays or binary formats in Python, always prioritize C-backed string/bytes methods over manual loops. Pre-compute translation tables at the module level for zero-overhead mapping.
