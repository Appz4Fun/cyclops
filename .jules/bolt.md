## 2024-07-24 - Optimize yEnc decoding

**Learning:** Manual byte-by-byte iteration in Python is extremely slow and causes major interpreter overhead. Using C-backed methods like `bytes.translate()` and `bytes.find()` instead can yield >50% performance improvements for byte processing tasks. Furthermore, calculating standard unescaped yEnc bytes can be precomputed into a translation table, and escaped characters algebraically simplify from `(char - 64 - 42) % 256` to `(char - 106) % 256`.
**Action:** When handling string or byte processing in loops, default to bulk C-backed operations, `translate` tables, and `find` methods over manual indices. Look for opportunities to handle the common fast path (e.g., no escapes) separately from edge cases.
