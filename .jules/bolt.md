## 2024-05-24 - yEnc decoding optimizations in Python
**Learning:** Processing byte strings character-by-character in Python is extremely slow. Using C-backed `bytes.translate()` and `bytes.find()` can yield >30x performance improvements for yEnc decoding while handling edge cases like line boundaries and consecutive escapes correctly.
**Action:** Prioritize C-backed built-in methods over manual iteration for byte processing, precomputing translation tables as module constants.
