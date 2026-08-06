## 2024-05-20 - yEnc Decoding Bottleneck
**Learning:** Manual byte-by-byte iteration is a severe bottleneck for yEnc decoding in Python.
**Action:** Prioritize C-backed built-in methods like bytes.translate() and bytes.find().
