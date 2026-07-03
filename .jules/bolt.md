## 2024-07-03 - [yEnc decoding in Python]
**Learning:** Manual byte-by-byte iteration using a `while` loop in Python for parsing yEnc strings is extremely slow due to the interpreter overhead for each mathematical operation. C-backed methods are heavily preferred.
**Action:** When manipulating or decoding strings and bytes in Python, aggressively look for opportunities to replace manual loops with `bytes.translate()`, `bytes.find()`, or similar native C-backed built-in functions.
