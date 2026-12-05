## 2024-07-03 - [yEnc Decode Performance]
**Learning:** Manual byte-by-byte iteration in Python (`for byte in line: ... decoded.append(...)`) is extremely slow for data-heavy operations like yEnc decoding.
**Action:** Always favor C-backed string methods like `bytes.translate()` and `bytes.find()` when doing bulk byte manipulations. They provide massive performance gains (~80% speedup) without adding significant complexity, provided you pre-calculate any necessary translation tables. Remember to add comments explaining the optimization so future developers understand the reasoning.
