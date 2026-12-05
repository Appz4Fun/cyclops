## 2024-06-25 - Python yEnc Decoding Bottleneck
**Learning:** Manual byte-by-byte iteration in Python loops (e.g., `for byte in line`) is incredibly slow for yEnc decoding compared to C-backed built-in methods. Using `bytes.find()` and `bytes.translate()` with a pre-computed translation table yields a ~6.5x performance improvement.
**Action:** Always prefer vectorized or C-backed string/byte processing operations over Python-level loops for hot paths like data decoding. When dealing with escaping (like the `=` character in yEnc), process the segments between escapes using `translate()`.
