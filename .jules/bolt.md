## 2026-08-03 - [yEnc Processing Optimization]
**Learning:** When decoding yEnc, manual byte-by-byte iteration in Python is very slow. Built-in C-backed methods like bytes.translate() and bytes.find() offer near an order-of-magnitude speedup.
**Action:** Use bytes.translate() for bulk transformations, bytes.find() for locates, define translation tables as module-level constants, and simplify algebraically ((char - 106) % 256) for escaped bytes.
