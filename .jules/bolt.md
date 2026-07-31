## 2024-07-31 - [Optimize yEnc decoding with bytes.translate]
**Learning:** Manual byte-by-byte iteration in Python is exceptionally slow compared to C-backed built-in methods. Using `bytes.translate()` and `bytes.find()` for yEnc decoding offers massive speedups by avoiding Python-level loop overhead.
**Action:** When working with byte string transformations, always prefer C-backed built-in methods like `bytes.translate()` and `bytes.find()` over manual loops. Define translation tables as module-level constants to avoid recreation overhead.
