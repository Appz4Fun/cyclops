
## 2024-05-18 - [Optimize yEnc decoding with translate and find]
**Learning:** For byte string processing, especially yEnc decoding, manual byte-by-byte iteration in Python is incredibly slow. Using C-backed built-in functions like `bytes.translate()` and `bytes.find()` is significantly faster. Also, checking for dangling escapes on line boundaries using length instead of splitting by the escape character handles consecutive escapes correctly.
**Action:** When working with byte streams or implementing custom decoding loops, always try to offload the work to C-backed methods (`translate`, `find`, `split` when appropriate) before writing manual Python loops.
