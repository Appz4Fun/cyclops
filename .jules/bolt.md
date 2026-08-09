## 2024-05-24 - Optimizing yEnc byte string processing
**Learning:** Processing yEnc byte strings character-by-character in Python is a significant bottleneck. Using C-backed built-ins like `bytes.translate` and `bytes.find` drastically improves performance. Mathematical escapes can be algebraically simplified: `(char - 64 - 42) % 256 -> (char - 106) % 256`.
**Action:** Prioritize built-in byte array methods and pre-compute translation tables for heavy text/byte processing operations instead of manual iteration.
