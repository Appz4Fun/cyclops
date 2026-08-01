## 2024-08-01 - Avoid allocating unnecessary intermediate bytearrays in hot loops
**Learning:** When using bytes.translate() alongside bytes.find() to parse escapes in a fast path, allocating a new bytearray() per line instead of appending to the global buffer introduces minor overhead. The goal is to avoid all allocations where possible.
**Action:** Extend the main decoded output directly during the fallback loop for escape lines to squeeze out every drop of performance.
