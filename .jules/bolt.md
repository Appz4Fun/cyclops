## 2024-05-18 - yEnc Decoder Avoid Split
**Learning:** When parsing yEnc byte streams, using `bytes.split(b'=')` fails on consecutive escapes (e.g. `==`). Furthermore, escape sequences can dangle across line boundaries.
**Action:** Use `bytes.find()` to iterate through the stream tracking indexes. Use `bytes.translate()` for bulk un-escaping.
