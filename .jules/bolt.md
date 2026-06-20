## 2024-05-20 - [Optimize yEnc decoding with string methods]
**Learning:** Manual byte-by-byte iteration in Python is a massive bottleneck when processing large multi-part binaries like yEnc. `bytes.translate()` and `bytes.find()` allow pushing this heavy lifting down to C.
**Action:** When working on decoding byte streams in Python, evaluate whether standard C-backed string methods like `translate()`, `replace()`, or `find()` can emulate the same behavior faster than byte-by-byte manual looping.
