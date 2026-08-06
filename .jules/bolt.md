## 2026-08-06 - Optimize yEnc decoding with C-backed built-ins
**Learning:** In Python, byte-by-byte iteration is extremely slow. For yEnc decoding, which involves translating all bytes (subtracting 42) and handling escapes, replacing manual iteration with `bytes.translate` and `bytes.find` yields a >2x performance improvement. The escaped byte calculation `(char - 64 - 42) % 256` can also be algebraically simplified to `(char - 106) % 256`.
**Action:** Prioritize C-backed built-in string/bytes methods over manual loops for data processing.
