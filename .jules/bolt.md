## 2026-08-09 - Optimize yEnc decoding
**Learning:** Using C-backed methods like bytes.find() and bytes.translate() is significantly faster than manual byte-by-byte iteration for decoding yEnc data.
**Action:** Prioritize built-in C-backed string/bytes methods over manual Python loops for performance-critical byte processing.
