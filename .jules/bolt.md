## 2024-05-20 - yEnc Decoding Performance in Python
**Learning:** yEnc decoding in Python is heavily CPU-bound if done via byte-by-byte manual iteration in a `while` loop. The interpreter overhead per iteration dominates the runtime.
**Action:** Use C-backed string methods like `bytes.find()` and `bytes.translate()` along with `bytearray.extend()` to process bytes in bulk. A pre-computed translation table can handle non-escaped bytes efficiently, and processing escapes on a per-line basis dramatically reduces Python interpreter overhead, yielding ~15x performance improvements.
