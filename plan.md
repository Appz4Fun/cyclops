1. **Explore `verify_nzb.py` for performance bottlenecks**
   - The memory context clearly points to `_decode_yenc_lines` as a target for optimization.
   - The current implementation iterates byte-by-byte:
     ```python
     def _decode_yenc_lines(lines: Iterable[bytes]) -> bytes:
         decoded = bytearray()
         for line in lines:
             index = 0
             while index < len(line):
                 byte = line[index]
                 if byte == 61:
                     index += 1
                     if index >= len(line):
                         raise ValueError("dangling yEnc escape")
                     byte = (line[index] - 64) % 256
                 decoded.append((byte - 42) % 256)
                 index += 1
         return bytes(decoded)
     ```
   - The memory instruction states: "When optimizing Python byte string processing, such as yEnc decoding, prioritize C-backed built-in methods like `bytes.translate()` and `bytes.find()` over manual byte-by-byte iteration for significant performance gains. Define translation tables as module-level constants (e.g., `_YENC_TRANS_TABLE`) to avoid recreation overhead on every function call. Process escapes on a per-line basis rather than joining all lines to correctly identify dangling escapes at line boundaries. Avoid using `bytes.split()` for escape sequences, as it fails with consecutive escapes (e.g., `==`). When checking for dangling escapes, verify if the next character is out of bounds (`escape_pos + 1 >= len(line)`) rather than checking the last byte. For calculating escaped yEnc bytes, the standard logic `(char - 64 - 42) % 256` algebraically simplifies to `(char - 106) % 256`. Ensure the output of `bytearray.translate()` is explicitly cast back to immutable `bytes` to respect function type signatures (`-> bytes`)."
   - I will update `verify_nzb.py` with this exact optimization.

2. **Run tests**
   - Execute `python3 -B -m unittest -v` to ensure the new logic works exactly like the old logic.
   - Run `black verify_nzb.py`.

3. **Complete pre-commit steps**
   - Ensure proper testing, verification, review, and reflection are done.

4. **Submit change**
   - PR title: `⚡ Bolt: [improvement]`
   - Branch: `bolt-yenc-optimize`
