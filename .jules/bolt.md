## 2024-07-27 - [Optimizing yEnc decoding]
**Learning:** Python manual byte-by-byte iteration is extremely slow for decoding binary protocols like yEnc. `bytearray` appending byte-by-byte takes over 0.7s for a large benchmark load.
**Action:** Always prefer C-backed built-in methods like `bytes.translate()` combined with `bytes.find()` to locate escape characters when parsing escapes. Defining translation tables as constants outside functions avoids recreation overhead on every call.
