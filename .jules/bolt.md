## 2024-07-19 - [Optimize yEnc Decoding]
**Learning:** Python-level loops for byte-by-byte operations like yEnc decoding are significant bottlenecks. Utilizing C-backed built-in string methods like `bytes.translate()` and `bytes.find()` avoids manual loop iteration in Python and offers a major performance boost (in this case, roughly ~50-60% faster). Escapes are best handled by finding '=' and processing the translation block-by-block.
**Action:** Always prefer vectorized operations or C-backed string operations over manual byte/string iteration for heavy decoding loops in Python.
