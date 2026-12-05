# Flipsky DA32 compared with VESC float32-auto helpers

**Checkpoint:** 2026-12-05. **Finding:** the selected VESC sources and the
established Flipsky native helpers use the same mantissa/exponent decoding
formula, but their encoders are **not equivalent across the finite normal
domain**. VESC Tool and firmware first clamp magnitudes below `1.5e-38` to
positive zero. The established Flipsky DA32 helpers do not contain that
clamp. The VESC threshold includes some normal binary32 values.

There is a second, narrower distinction: VESC Tool tests a **double**
before conversion for `frexpf`, whereas the firmware helper accepts a
**float** and therefore tests after the caller's conversion. This can
produce different outcomes immediately around the threshold.

These are bounded source/native-formula observations. They neither prove
common provenance nor establish overall protocol or hardware compatibility.
No production VESC or Flipsky codec was changed by this comparison.

## 1. Exact sources and native evidence

| Source | Commit | File | Git blob |
|---|---|---|---|
| VESC Tool | `0f5324fce4a67e146379db37f7c19729574e8981` | `vbytearray.cpp` | `3788cdec2ab4798e3287ef4844d6318b35b24e58` |
| VESC Tool | Same commit | `vbytearray.h` | `fc6c7d1e74cceccf20f0d00b7e884271cb71b229` |
| VESC firmware | `636576dbf16f93e3a5f6e12f5d2e3cf38dead899` | `util/buffer.c` | `af7d8b9221577c1a9b4374f2ebe0298f2001dffd` |

The Tool C++ source was reused from the earlier pinned upstream audit.
The header and firmware buffer source were retrieved directly from the
official repositories at these commits. All three complete Git blob
hashes were recomputed before the selected functions were inspected.

Primary sources: [VByteArray implementation](https://github.com/vedderb/vesc_tool/blob/0f5324fce4a67e146379db37f7c19729574e8981/vbytearray.cpp),
[VByteArray interface](https://github.com/vedderb/vesc_tool/blob/0f5324fce4a67e146379db37f7c19729574e8981/vbytearray.h),
[firmware buffer helpers](https://github.com/vedderb/bldc/blob/636576dbf16f93e3a5f6e12f5d2e3cf38dead899/util/buffer.c).

The Flipsky side is the separately established
[DA32 native contract](DA32_NATIVE_CONTRACT_2026-12-05.md), specifically
Windows V1.7 encoder/decoder `0x49D270`/`0x49D570` and Android V1.6 ARM64
indexed encoder/decoder `0x34DF5C`/`0x34E4E8`. Its
[native evidence](../analysis-data/da32-contract-proof-20261205.json)
has SHA-256
`43674c228b84b67c9db406a705cda6d07daa3c5b4ca84205001c6713352807b0`.
No observation from those builds is assigned to another Flipsky build.

## 2. Formula and conversion comparison

| Property | Flipsky native helpers in scope | VESC Tool at pinned commit | VESC firmware at pinned commit |
|---|---|---|---|
| Encoder API input | Double, narrowed to float inside helper | Double | Float |
| Initial low-magnitude clamp | No corresponding branch in the established helper | `abs(double) < 1.5e-38` becomes +0 | `abs(float) < 1.5e-38` becomes +0 |
| Finite decomposition | `frexp`/`frexpf`, 23-bit fraction construction and exponent bias 126 | Same arithmetic after clamp/conversion | Same arithmetic after clamp |
| Encoded zero sign | Strict mantissa `< 0` test canonicalizes both zeros to +0 | Same finite result | Same finite result |
| Word order | Big-endian U32 | Big-endian U32 | Big-endian U32 |
| Decoder exponent extraction | Eight exponent bits and 23 fraction bits | Same fields | Same fields |
| Decoder zero path | Zero only if exponent and fraction are both zero; sign applied separately | Same source rule | Same source rule |
| Decoder exponent-255 handling | Same scaling formula; no IEEE NaN classification in the helper | No special IEEE classification in this helper | No special IEEE classification in this helper |

For a nonzero exponent/fraction pair, all three selected decoders form
`sign × (0.5 + fraction / 2^24) × 2^(exponent − 126)`, with a binary32
result. VESC uses `ldexpf`; Android also uses `ldexpf`; the Windows path
uses the recovered scaling helper followed by binary32 narrowing. The
returned API type is double for Tool/Flipsky and float for the firmware.

For exponent values 1–254, the expression is algebraically the familiar
normal IEEE value. For exponent zero with a nonzero fraction it is a
different formula from the IEEE subnormal value. For exponent 255 it
continues scaling rather than preserving IEEE NaN payload semantics.

## 3. The clamp changes normal values too

The smallest positive normal binary32 value is `2^-126`, approximately
`1.17549435e-38`. It lies below `1.5e-38`. Consequently, the VESC source
clamp covers more than the subnormal class mentioned in its comment.

Under ordinary nearest-even binary32 conversion, positive normal words
from **`00800000` through `00A355E5`** fall below the threshold. The next
word, **`00A355E6`**, represents approximately `1.500000042698307e-38` and
is retained. The same magnitude boundary applies to negative inputs.

The following are **formula-model predictions**, not captured output from
a running application or controller:

| Input | Flipsky helper formula | VESC Tool source model | VESC firmware source model |
|---|---|---|---|
| −0 | `00000000` | `00000000` | `00000000` |
| 1.5 | `3FC00000` | `3FC00000` | `3FC00000` |
| Smallest positive normal, `2^-126` | `00800000` | `00000000` | `00000000` |
| Binary32 word `00A355E5` | `00A355E5` | `00000000` | `00000000` |
| Binary32 word `00A355E6` | `00A355E6` | `00A355E6` | `00A355E6` |
| Smallest positive subnormal, `2^-149` | `75000000` from the unrestricted formula | `00000000` | `00000000` |

The last row is outside the project's supported Flipsky codec domain: the
strict production codec rejects a subnormal result instead of exposing
that unrestricted formula prediction. The normal-value rows demonstrate
the encoder distinction even within the supported Flipsky normal domain.

### Threshold ordering matters

The binary64 value immediately below the `1.5e-38` literal is still
rounded to binary32 word `00A355E6`. VESC Tool observes the original
double below the threshold and emits zero in the model. Passing the
corresponding converted float to the firmware API places it above the
threshold, so the firmware model emits `00A355E6`. Flipsky's helper model
also retains `00A355E6` because it has no corresponding clamp.

This comparison explicitly accounts for different API input types; it
does not suggest that the float-only firmware helper receives an
unconverted double.

## 4. Special classes and the limit of arithmetic similarity

The shared decoder formula yields these predictions with nearest-even
narrowing and gradual underflow:

| Received word | Common formula result as binary32 | Interpretation |
|---|---|---|
| `80000000` | `80000000` | The separately applied sign preserves received −0 |
| `00000001` | `00400000` | Not the corresponding IEEE subnormal value |
| `007FFFFF` | `00800000` | Rounds to the smallest normal in this model |
| `7FC00000` | `7F800000` | Scaling overflows to +infinity; IEEE NaN payload is not preserved |

The strict Flipsky codec intentionally rejects the nonzero exponent-zero
and exponent-255 wire classes. Those policy rejections are not branches
claimed to exist in the recovered native helper or in the VESC sources.

Native encoding of NaN/infinity remains outside this comparison's modeled
domain. Neither selected VESC encoder has an explicit nonfinite-value
guard in this path. Library corner behavior and floating-to-integer
conversions prevent assigning a portable wire result merely from the
similar-looking source. Runtime FPU modes, build flags and platform math
libraries have not been measured.

## 5. Retained analysis and reproduction

The [source and prediction JSON](../analysis-data/da32-vesc-auto-comparison-20261205.json)
records complete source identities, exact selected function ranges/body
hashes, the threshold boundary, twelve encoding vectors, nine decoding
vectors and explicit model assumptions. The
[comparison script](../scripts/compare_da32_vesc_auto.py) reproduces these
records from the three pinned source files and existing Flipsky proof:

```bash
python3 scripts/compare_da32_vesc_auto.py \
  --tool-source /path/to/vesc_tool/vbytearray.cpp \
  --tool-header /path/to/vesc_tool/vbytearray.h \
  --firmware-source /path/to/bldc/util/buffer.c \
  --flipsky-proof analysis-data/da32-contract-proof-20261205.json \
  --output /path/to/new-da32-vesc-auto-comparison.json
```

This is an offline source/formula comparison, not a native execution test.
No additional completion percentage is derived. Commands, framing,
parameter semantics, buffer preconditions and device acceptance remain
separate questions even where this scalar arithmetic agrees.
