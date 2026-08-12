## 2024-05-24 - yEnc Decoding Bottleneck
**Learning:** Manual byte-by-byte iteration in Python for yEnc decoding is a severe bottleneck.
**Action:** Use C-backed bytes.find() and bytes.translate() for bulk processing.
