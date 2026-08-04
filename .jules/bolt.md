## 2026-08-04 - yEnc Decoding Bottleneck
**Learning:** Python's byte-by-byte iteration is extremely slow for yEnc decoding. C-backed methods provide ~4x speedup.
**Action:** Prioritize bytes.translate() and bytes.find() over manual byte iteration for processing byte strings.
