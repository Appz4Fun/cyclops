## 2024-05-23 - [yEnc decoding optimization]
**Learning:** yEnc decoding in Python can be severely bottlenecked by byte-by-byte manual iteration in a while loop. We can massively speed this up by translating bytes in chunks using `bytes.translate()` combined with `bytearray.extend()` and slicing. Finding the escape characters directly using `bytes.find()` avoids checking every byte manually.
**Action:** Prioritize built-in C-backed string/bytes methods over manual loops for byte sequence decoding/translation in performance-critical paths.
