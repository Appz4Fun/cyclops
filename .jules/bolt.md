## 2026-08-02 - [Optimize yEnc decoding]
**Learning:** Manual byte-by-byte iteration in Python is very slow compared to C-backed built-in methods like bytes.translate() and bytes.find(). Algebraic simplification of the yEnc calculation from (char - 64 - 42) % 256 to (char - 106) % 256 is possible.
**Action:** Prioritize built-in C-backed methods for byte processing and define translation tables as module-level constants to avoid recreation overhead.
