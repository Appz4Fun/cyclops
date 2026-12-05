
## 2025-02-12 - Optimize yEnc Decoding Bottleneck
**Learning:** Python manual byte iteration `while index < len(line)` is surprisingly slow compared to C-backed functions, specifically for yEnc decoding inside `_decode_yenc_lines`. `bytes.translate()` combined with `bytes.find()` is ~30% faster in Python for yEnc sequences because it pushes loop and decoding work down to C.
**Action:** Next time when writing parsers or decoders involving heavy byte string manipulation, prioritize C-backed operations like `translate()` and avoid manually iterating through large buffers character by character.
