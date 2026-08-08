## 2024-08-08 - Optimize yEnc Decoding
**Learning:** Python byte-by-byte iteration is extremely slow. Replacing a while loop that individually processes bytes with C-backed operations like bytes.translate() and bytes.find() can reduce decoding time by more than 50% for yEnc data.
**Action:** Prioritize built-in C-backed methods for byte manipulation.
