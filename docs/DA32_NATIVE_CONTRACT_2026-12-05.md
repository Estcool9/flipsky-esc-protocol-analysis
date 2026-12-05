# DA32 configuration values: the native format is not a complete IEEE float codec

**Checkpoint:** 2026-12-05. **Scope:** Windows V1.7 original PE and its exact distributed wrapper, plus Android V1.6 ARM64. **Finding:** configuration type `valType=1, valueTET=9` uses a manual DA32 mantissa/exponent algorithm. Its finite normal values have IEEE binary32 bits, but encoding **−0 produces +0**, and the decoder's subnormal/special-class arithmetic differs from a generic IEEE decoder.

The earlier `struct.pack`/`struct.unpack` implementation and negative-zero encoding test therefore claimed too much. The corrected configuration codec explicitly supports **zero and finite normal binary32 values**, canonicalizes encoded zero, and rejects the other wire classes with a `SetupValueError`. A separate analysis model records the recovered arithmetic without treating its corner-case predictions as observed target execution.

## 1. Artifact and function identity

| Artifact | SHA-256 |
|---|---|
| Windows V1.7 distributed wrapper | `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38` |
| Windows V1.7 VFS original PE | `e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c` |
| Android V1.6 ARM64 library | `7fba6a69f3719b70dfb7eee87c97e41aad2d8f48d1feec7058a0e5975a5ea2fc` |

The [native evidence](../analysis-data/da32-contract-proof-20261205.json) verifies the exact two retained decompile indexes, their target/profile identities, **ten export-file digests**, **12 aligned instruction windows**, and the relevant math bindings. The original/wrapper `.text`, `.rdata` and `.idata` sections are completely equal. No application, device or native-analysis session was executed or opened.

The Windows preferred image base is **0x400000**. The indexed Android image uses **Ghidra address = ELF symbol value + 0x100000**, checked directly against its dynamic symbols:

| Role | Windows preferred VA | Android ELF symbol VA | Android indexed VA |
|---|---:|---:|---:|
| Encode DA32 | `0x49D270` | `0x24DF5C` | `0x34DF5C` |
| Decode DA32 | `0x49D570` | `0x24E4E8` | `0x34E4E8` |
| Per-value encoder containing type-9 branch | `0x4A0790` | `0x2519B4` | `0x3519B4` |
| Per-value decoder containing type-9 branch | `0x4A0B70` | `0x251E70` | `0x351E70` |

The exact Android symbol names are `ValueByteArr::valueDecomposeDA32(double)` for **encoding**, and `ValueByteArr::valueComposeDA32()` for **decoding**. The earlier primitive table put these names in the opposite order relative to its addresses. The corrected table retains ELF coordinates; this report supplies both systems explicitly.

The math dependencies are independently resolved:

- Windows `0x4C29DC` jumps through IAT **0xF59F88**, imported as `msvcrt.dll!frexp`.
- Windows helper **0x4C1CA0** contains the `fscale` operation used by the decoder.
- Android PLT **0x1F3390** resolves through ELF GOT **0x883010** to `frexpf`.
- Android PLT **0x1F6310** resolves through ELF GOT **0x8847D0** to `ldexpf`.

These are PE/ELF static bindings. Loaded-library behavior and the processes' floating-point control modes were not measured.

## 2. Encoder: binary32 narrowing, manual fields and strict sign test

Both helpers first narrow their double input to a binary32 value. They then obtain a mantissa `s` and exponent `e` through `frexp`/`frexpf`. For a finite nonzero input, the magnitude of `s` is in the interval [0.5, 1).

The observed operations construct:

```text
M = truncate((abs(s) - 0.5) * 2^24) & 0x7FFFFF
E = (e + 126) & 0xFF
word = (E << 23) | M
if s < 0: word |= 0x80000000
```

The zero path leaves the fraction and exponent zero. Crucially, the sign test is **strictly less than zero**, not a sign-bit copy. A negative zero mantissa does not satisfy it. Therefore both +0 and −0 encode as **`00000000`**.

Windows implements the comparison at **0x49D30A–0x49D30E** with an x87 comparison and conditional move. Android compares the float mantissa with zero at **0x34E010**, skips the sign-OR on the nonnegative branch, and writes the result at **0x34E034**. The Windows integer conversion temporarily selects truncation; Android uses `FCVTZU`. These instruction details resolve ambiguities in the retained pseudocode.

For finite normal binary32 inputs, the reconstructed fields are the familiar IEEE sign/exponent/fraction bits. That normal-domain equivalence does not extend automatically to subnormal inputs, overflow, NaN or infinity.

Evidence: the two `encode_formula` windows, the two `type9_encoder_binding` windows, math bindings and constants in the JSON.

## 3. Decoder: the exponent-zero case is not generic IEEE subnormal handling

The reader extracts sign `S`, exponent `E` and fraction `M` from a big-endian word. It has a zero case only when **both E and M are zero**. Otherwise it constructs:

```text
significand = 0.5 + M / 2^24
value = ldexp(sign * significand, E - 126)
result is narrowed to binary32
```

The sign is applied separately, including on zero. A received `80000000` consequently selects negative zero before the scale operation. The strict offline decoder preserves that sign, while the encoder canonicalizes it. Encode and decode need not preserve every input bit pattern through a round trip.

For exponent values **1 through 254**, the expression is algebraically the normal IEEE value:

`(0.5 + M/2^24) × 2^(E−126) = (1 + M/2^23) × 2^(E−127)`.

For **E=0, M≠0**, the native path still adds 0.5 and uses exponent -126. A generic IEEE subnormal decoder instead uses `M × 2^-149`. These are different formulas. For **E=255**, there is no native NaN-payload classification in this helper; it runs the same scaling expression. A plain `struct.unpack('>f')` is therefore not a faithful general decoder for these classes.

Evidence: Windows **0x49D579–0x49D5D2**, Android **0x34E524–0x34E5D4**, and the two type-9 decoder binding windows.

## 4. Analysis predictions are kept separate from supported codec behavior

[`model_da32_reference.py`](../scripts/model_da32_reference.py) evaluates the recovered formulas under explicitly chosen assumptions: nearest-even binary32 conversion and gradual underflow. [The derived vector file](../analysis-data/da32-reference-vectors-20261205.json) is labeled **analysis-only prediction**, not target execution.

Examples illustrating why a general IEEE interpretation fails:

| Model input | Formula-model prediction | Status |
|---|---|---|
| Encode −0 | DA32 `00000000` | Supported by the native strict sign branch |
| Encode smallest positive binary32 subnormal, `2^-149` | DA32 `75000000` after exponent masking | Prediction outside production codec domain |
| Decode DA32 word `00000001` | Binary32 result bits `00400000` | Prediction with assumed rounding/underflow |
| Decode DA32 word `007FFFFF` | Binary32 result bits `00800000` | Prediction with assumed rounding/underflow |
| Decode DA32 word `7FC00000` | Positive infinity under the reference conversion | Prediction; not preservation of an IEEE NaN |

The encoding of NaN/infinity is not modeled as a recovered runtime contract. Behavior involving library corner cases, integer-conversion exceptions, unmasked floating exceptions, flush-to-zero settings or a different rounding mode remains unmeasured.

## 5. Bounded codec correction and caller behavior

[`ftesc_da32.py`](../scripts/ftesc_da32.py) now provides the deliberately bounded `encode_da32` and `decode_da32` functions. The existing `ftesc_setup_serializer.py` routes its type-9 branches through them and translates errors into the existing `SetupValueError` family.

| Input/wire class | Encoder | Decoder |
|---|---|---|
| Finite normal binary32 | Encode its four big-endian bytes | Decode normally |
| Positive zero | Encode `00000000` | Preserve positive zero |
| Negative zero | Encode `00000000` | Preserve received negative zero |
| Subnormal after narrowing / exponent-zero nonzero fraction | Reject with explicit domain error | Reject with explicit domain error |
| NaN, infinity, exponent-255 words | Reject | Reject |
| Finite input overflowing binary32 | Reject with range error | Not applicable |

Classification is performed **after the input is narrowed to binary32**, as in the native helper. An input that narrows all the way to zero is classified as zero under the offline conversion. This remains an offline model with the stated arithmetic assumptions, not an observation of the target's FPU state.

Caller search identifies the configuration request builders in `ftesc_requests.py` and setup response wrappers in `ftesc_responses.py`. Their signatures and marker/order handling are unchanged. The shared response wrappers also use this stricter codec for other version-specific profiles; this is an explicit supported-domain policy, not new proof about every build's special-value handling. Marker failures remain distinct from metadata/numeric errors.

The old test asserting that type-9 encoding preserves −0's IEEE sign bit is corrected. New tests cover the supported normal boundaries, both zero directions, explicit rejection classes and the separation between the strict codec and formula model. No raw special-class predictions are silently introduced into the configuration encoder.

## 6. Exact catalog impact

The [catalog audit](../analysis-data/da32-catalog-impact-20261205.json) reads the current restored `analysis-data/parameter-catalog.json`:

- SHA-256: **`e5c9642782a6befe1d50d1be12995b20c661b068e43d62b26ea3066b99448bdf`**.
- Size: **959,082 bytes**.
- Total rows: **1,152**, including repeated parameters across profiles.
- DA32 rows: **717**.
- DA32 initializers after binary32 narrowing: **695 finite normal values and 22 positive zeros**.
- Initializer bytes compared with the previous codec: **717**, with **zero changed outputs and zero rejected initializers**.

The audit also classifies the declared endpoints: minimums contain 229 normal values and 488 zeros; maximums contain 679 normal values and 38 zeros. No endpoint in this snapshot belongs to a special/subnormal class. This does **not** show that every real number between the declared endpoints is in the codec's supported domain.

These are catalog-row counts, not unique device counts, semantic-completion percentages or hardware coverage.

## 7. Verification and reproduction

The collector completed on the analysis host as `rea`. Its output SHA-256 is **`43674c228b84b67c9db406a705cda6d07daa3c5b4ca84205001c6713352807b0`**; its script SHA-256 is **`cec7e6bd2b39bdc119c71e4ee617599c8d254b2c990ab2d49c3d93d1d3c45aeb`**. The collector uses only existing indexes/exports and bounded PE/ELF reads.

**27 DA32/serializer tests, 28 existing response tests and 19 existing request tests passed** (74 targeted tests), covering the changed branch and both wrapper families. The five Python modules also pass compilation. The exact catalog comparison passed for all 717 DA32 initializers. These checks do not substitute for target execution.

Run the native collector with the five exact paths listed under `inputs` in its evidence file:

```bash
python3 scripts/inspect_da32_contract.py \
  --wrapper /path/to/distributed-v17.exe \
  --windows-pe /path/to/vfs-original-v17.exe \
  --windows-index /path/to/windows-decompile-index.json \
  --android-elf /path/to/android-v16-arm64.so \
  --android-index /path/to/android-decompile-index.json \
  --output /path/to/new-da32-proof.json

python3 -m scripts.audit_da32_catalog \
  --catalog analysis-data/parameter-catalog.json \
  --output /path/to/new-da32-catalog-impact.json
```

Both output paths must be new files. Hardware/SKU applicability, runtime FPU controls and the excluded native corner cases remain separate work. The result closes the bounded normal/zero DA32 contract and removes an incorrect broad equivalence claim; it does not raise hardware validation or assign a subjective project percentage.
