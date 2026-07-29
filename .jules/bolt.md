## 2024-05-14 - Optimize yEnc decoding
**Learning:** Using C-backed bytes.translate() and bytes.find() is significantly faster than manual byte-by-byte iteration for yEnc decoding.
**Action:** Use these built-ins for byte manipulation and define translation tables as module-level constants.
