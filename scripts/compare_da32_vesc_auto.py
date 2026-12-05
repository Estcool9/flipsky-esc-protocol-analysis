"""Bounded source/formula comparison of Flipsky DA32 and VESC float32 auto.

Produces analysis-only predictions under stated FP assumptions. It does not
compile/execute native samples, import production codecs or access hardware.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct

PINS = {
    'tool_source': ('vedderb/vesc_tool', '0f5324fce4a67e146379db37f7c19729574e8981',
                    'vbytearray.cpp', '3788cdec2ab4798e3287ef4844d6318b35b24e58'),
    'tool_header': ('vedderb/vesc_tool', '0f5324fce4a67e146379db37f7c19729574e8981',
                    'vbytearray.h', 'fc6c7d1e74cceccf20f0d00b7e884271cb71b229'),
    'firmware_source': ('vedderb/bldc', '636576dbf16f93e3a5f6e12f5d2e3cf38dead899',
                        'util/buffer.c', 'af7d8b9221577c1a9b4374f2ebe0298f2001dffd'),
}
FUNCTIONS = {
    'tool_source': ['void VByteArray::vbAppendDouble32Auto(', 'double VByteArray::vbPopFrontDouble32Auto(',
                    'void VByteArray::vbAppendUint32(', 'quint32 VByteArray::vbPopFrontUint32('],
    'firmware_source': ['void buffer_append_float32_auto(', 'float buffer_get_float32_auto(',
                        'void buffer_append_uint32(', 'uint32_t buffer_get_uint32('],
}
THRESHOLD = 1.5e-38


def f32(n):
    try:
        return struct.unpack('>f', struct.pack('>f', n))[0]
    except OverflowError:
        return math.copysign(math.inf, n)


def formula_encode(n):
    if not math.isfinite(n):
        raise ValueError('native nonfinite encoding is intentionally not modeled')
    s, e = math.frexp(n)
    frac = 0
    if abs(s) >= 0.5:
        frac = int((abs(s) - 0.5) * 16777216.0) & 0x7fffff
        e += 126
    return ((e & 255) << 23) | frac | (0x80000000 if s < 0 else 0)


def encode_predictions(n):
    narrowed = f32(n)
    flip = formula_encode(narrowed)
    tool = formula_encode(f32(0.0 if abs(n) < THRESHOLD else n))
    firmware = formula_encode(0.0 if abs(narrowed) < THRESHOLD else narrowed)
    bits = int.from_bytes(struct.pack('>f', narrowed), 'big')
    exp, frac = (bits >> 23) & 255, bits & 0x7fffff
    return {'input_double_hex': n.hex(), 'input_narrowed_binary32': f'{bits:08x}',
            'flipsky_formula': f'{flip:08x}', 'vesc_tool_source_model': f'{tool:08x}',
            'vesc_firmware_source_model': f'{firmware:08x}',
            'flipsky_strict_codec_domain': exp not in (0, 255) or (exp == 0 and frac == 0)}


def decode_prediction(word):
    e, frac = (word >> 23) & 255, word & 0x7fffff
    mantissa = 0.0
    if e or frac:
        mantissa = f32(0.5 + frac / 16777216.0)
        e -= 126
    if word & 0x80000000:
        mantissa = -mantissa
    result = f32(math.ldexp(mantissa, e))
    return {'wire_word': f'{word:08x}', 'common_formula_result_binary32': struct.pack('>f', result).hex(),
            'result_hex': result.hex(),
            'flipsky_strict_codec_domain': (word >> 23) & 255 not in (0, 255) or (word & 0x7fffffff) == 0}


def body(text, signature):
    found = list(re.finditer('^' + re.escape(signature), text, re.MULTILINE))
    if len(found) != 1:
        raise ValueError('missing or ambiguous function: ' + signature)
    start = found[0].start()
    begin = text.index('{', start)
    end, depth = begin + 1, 1
    while depth and end < len(text):
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    if depth:
        raise ValueError('unbalanced source function')
    raw = text[start:end].encode()
    return {'signature_prefix': signature, 'start_line': text[:start].count('\n') + 1,
            'end_line': text[:end].count('\n') + 1, 'bytes': len(raw),
            'sha256': hashlib.sha256(raw).hexdigest()}


def compare(args):
    sources = []
    for key, (repo, commit, file, expected) in PINS.items():
        raw = getattr(args, key).read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        if blob != expected:
            raise ValueError('source blob mismatch: ' + key)
        text = raw.decode()
        sources.append({'repository': repo, 'commit': commit, 'path': file,
                        'url': 'https://github.com/' + repo + '/blob/' + commit + '/' + file,
                        'git_blob_sha1': blob, 'sha256': hashlib.sha256(raw).hexdigest(),
                        'bytes': len(raw), 'selected_functions': [body(text, s) for s in FUNCTIONS.get(key, [])]})
    proof = args.flipsky_proof.read_bytes()
    if hashlib.sha256(proof).hexdigest() != '43674c228b84b67c9db406a705cda6d07daa3c5b4ca84205001c6713352807b0':
        raise ValueError('native Flipsky proof identity mismatch')
    threshold_bits = int.from_bytes(struct.pack('>f', THRESHOLD), 'big')
    above = f32(THRESHOLD)
    first_retained = threshold_bits if above >= THRESHOLD else threshold_bits + 1
    decode_float = lambda n: struct.unpack('>f', n.to_bytes(4, 'big'))[0]
    vectors = [('positive_zero', 0.0), ('negative_zero', -0.0), ('ordinary_normal', 1.5),
               ('smallest_positive_normal', 2.0**-126), ('smallest_negative_normal', -(2.0**-126)),
               ('last_positive_normal_below_clamp', decode_float(first_retained - 1)),
               ('first_positive_normal_above_clamp', decode_float(first_retained)),
               ('double_just_below_clamp', math.nextafter(THRESHOLD, 0.0)),
               ('double_threshold_literal', THRESHOLD),
               ('smallest_positive_subnormal', 2.0**-149),
               ('largest_positive_subnormal', decode_float(0x7fffff)),
               ('largest_finite_binary32', decode_float(0x7f7fffff))]
    return {'schema_version': 1, 'date': '2026-12-05', 'sources': sources,
            'flipsky_native_evidence': {'path': str(args.flipsky_proof), 'sha256': hashlib.sha256(proof).hexdigest(),
                'windows_encode': '0x49d270', 'windows_decode': '0x49d570',
                'android_encode_ghidra': '0x34df5c', 'android_decode_ghidra': '0x34e4e8'},
            'source_observations': {'byte_order': 'big-endian uint32 in all selected helpers',
                'vesc_encode_clamp': 'abs(input) < 1.5e-38 -> positive zero',
                'vesc_tool_input': 'double, clamp before conversion for frexpf',
                'vesc_firmware_input': 'float, clamp after caller conversion to float',
                'flipsky_input': 'double narrowed to float; no corresponding clamp in the established native helper',
                'common_nonzero_decode_formula': 'ldexp(sign*(0.5 + fraction/2^24), exponent-126), narrowed to binary32',
                'encode_negative_zero': 'canonical positive zero in the finite formula',
                'decode_negative_zero': 'sign applied separately to zero',
                'nonfinite_encode': 'no portable/native runtime claim; intentionally unmodeled'},
            'clamp_boundary_model': {'threshold_double_hex': THRESHOLD.hex(),
                'threshold_rounded_binary32': f'{threshold_bits:08x}',
                'first_retained_positive_normal_word': f'{first_retained:08x}',
                'last_clamped_positive_normal_word': f'{first_retained-1:08x}',
                'positive_normal_bit_patterns_below_threshold': first_retained - 0x800000},
            'encode_predictions': [dict(label=label, **encode_predictions(n)) for label, n in vectors],
            'decode_predictions': [decode_prediction(x) for x in (0, 0x80000000, 0x3fc00000, 0x00800000,
                1, 0x007fffff, 0x7f800000, 0x7fc00000, 0xffc00000)],
            'model_status': 'analysis-only formula predictions, not execution of VESC or Flipsky',
            'model_assumptions': ['nearest-even binary32 narrowing', 'gradual underflow',
                'standard finite frexp/ldexp behavior', 'ordinary source floating-point semantics without fast-math rewrites'],
            'limitations': ['Shared arithmetic does not establish copying, common provenance or full protocol compatibility.',
                'Different APIs, buffer contracts, commands, parameters and hardware remain separate.',
                'Flipsky production codec deliberately rejects subnormal and exponent-255 classes, unlike the formula model.',
                'Runtime FPU state, library corner behavior and native NaN/infinity encoding are not established.',
                'No VESC codec, central project document or percentage is modified.']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in PINS:
        p.add_argument('--' + key.replace('_', '-'), type=Path, required=True)
    p.add_argument('--flipsky-proof', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    result = compare(args)
    result['script_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    with args.output.open('x') as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write('\n')
    print(json.dumps(result['clamp_boundary_model']))


if __name__ == '__main__':
    main()
