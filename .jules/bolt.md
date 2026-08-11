## 2024-05-24 - [yEnc decoding optimization]
**Learning:** yEnc decoding in Python can be extremely slow using manual byte iteration. C-backed operations like bytes.translate and bytes.find give massive speedups.
**Action:** Always prefer C-backed built-in methods like translate/find over manual byte processing for strings or byte arrays.
