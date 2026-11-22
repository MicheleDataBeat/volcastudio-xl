"""Lossless LMX2/LMX3/LMX5/LMX6 validation and read helpers; timing edits in all four.

Parts and steps in the public helpers are numbered 1–10 and 1–16. Motion
parameters use the device's 0–10 control indices. Packed motion contains the
three original raw cells (absent 0, present 128–255), without quantization.

LMX5, the DataBeat OS 1.1 pattern format, is LMX3 plus two packed codes for
each part and step (part offsets relative to part*256):

* P1 in rows 0, 2, 8 (0x40+s low byte, 0x60+s, 0xc0+s high byte), 24 bits:
  N1 = i0 + 129*i1 + 16641*i5 + 129^3*x1 with x1 = E + 2*B; N1 >= 4*129^3 is
  invalid. Lanes of parameters 0, 1, 5: 0 absent, 128–255 -> raw-127.
* P2 in rows 9–12 (0xd0+s byte 0, 0xe0+s, 0xf0+s, 0x100+s byte 3), 32 bits:
  N2 = j6 + 137*j7 + 18769*j8 + 2721505*j9 + 394618225*r; N2 >= 5*394618225 is
  invalid. EG lanes (parameters 6, 7): 0, tags 1–8, 128–255 -> raw-119; slice
  lanes (8, 9): 0, tags 1–16, 128–255 -> raw-111. EG 9–127 and slice 17–127
  cannot be represented.
* Step states: E 1 = the step's note makes no echo; r 0 = the part's ratchet,
  1–4 = that many hits; B of step k 1 = the part is excluded in logical bar
  k+1 of 16. Byte 0x3b of every part is reserved (zero).
* Byte 0xa26+part: echo count bits 0–2 (at most four act), spacing index bits
  3–5 in the new table (1/32, 1/16t, 1/16, 1/8t, 1/8, dotted 1/8, 1/4, 1/2),
  part ratchet bits 6–7. Everything else is LMX3 byte for byte.
* The firmware reads an invalid P1 closed (motion of 0, 1, 5 absent, no echo,
  part excluded) and an invalid P2 closed (motion of 6–9 absent, one hit). The
  step-state readers here return those closed values; the motion readers and
  validation refuse invalid codes; writers refuse invalid codes, cells that
  cannot be represented and values out of range, changing no byte.

LMX6, the DataBeat OS 1.1 pattern format with Echo A/B per step, keeps the
LMX5 rows, lanes, radices, triplet and part byte 0xa26+part; the two extras and
byte 0x3b change meaning:

* P1: N1 = i0 + 129*i1 + 16641*i5 + 129^3*e, Echo state e 0–6; N1 >= 7*129^3 is
  invalid.
* P2: N2 = j6 + 137*j7 + 18769*j8 + 2721505*j9 + 394618225*x2 with x2 = B + 2*r
  (B 0–1 as in LMX5, r 0–4); N2 >= 10*394618225 is invalid.
* Echo state e of a step, with its panel word: 0 A.-- (spacing A, the part's
  echoes; the default), 1 OFF (no echo), 2 b.-- (spacing B, the part's echoes),
  3–6 b.01–b.04 (spacing B, e-2 echoes whatever the part's count, also 0). The
  knob orders them OFF, A.--, b.--, b.01 … b.04 and stops at both ends.
* Byte 0x3b of every part: bits 0–2 spacing B (pads 9–16, the same eight values
  as spacing A on pads 1–8), bits 3–7 zero.
* The firmware reads an invalid P1 closed (motion of 0, 1, 5 absent, OFF) and an
  invalid P2 closed (motion of 6–9 absent, one hit, part excluded); readers,
  validation and writers here behave as for LMX5.

LMX4 never left the laboratory and is not accepted.
"""
import struct
from fractions import Fraction

from .patterns import Pattern, LMX5_PROFILE, LMX6_PROFILE

MAGIC = b'LMX2'
INTERNAL_MAGIC = b'LMX3'
LMX5_MAGIC = b'LMX5'
LMX6_MAGIC = b'LMX6'
MAGIC_OFFSET = 0xa20
PREDICTABILITY_MASKS = (0xff, 0x01, 0x80, 0x11, 0x88, 0x55, 0xaa, 0x77, 0xee,
                         0x51, 0x15, 0x45, 0x57, 0xae, 0xea, 0xa8)
PREDICTABILITY_LABELS = ('ALL', 'X0000000', '0000000X', 'X000X000', '000X000X',
                         'X0X0X0X0', '0X0X0X0X', 'XXX0XXX0', '0XXX0XXX',
                         'X000X0X0', 'X0X0X000', 'X0X000X0', 'XXX0X0X0',
                         '0XXX0X0X', '0X0X0XXX', '000X0X0X')
INTERNAL_PREDICTABILITY_MASKS = (255,1,128,17,136,21,168,69,73,81,85,254,127,238,119,234,87,186,182,174,170,15,240,36)
PREDICTABILITY_OFFSETS = (0x35, 0x36, 0x37, 0x39)
MOTION_ROWS = (0, 2, 4, 6, 7, 8, 9, 10, 11, 12, 13)
PACKED_PARAMS = (3, 4, 10)
RADIX = 129
PACKED_LIMIT = RADIX ** 3
MICRO_OFFSETS = (0x26, 0x27, 0x38, 0x3a, 0x3c, 0x3d, 0x3e, 0x3f)
JOINT_LIMIT = len(INTERNAL_PREDICTABILITY_MASKS) * PACKED_LIMIT   # LMX3/LMX5 triplet code
# LMX5 P1: parameters 0, 1, 5 (level, pan, pitch EG int) with E and B.
P1_PARAMS = (0, 1, 5)
P1_OFFSETS = (0x40, 0x60, 0xc0)
P1_LIMIT = 4 * PACKED_LIMIT
# LMX5 P2: parameters 6, 7 (EG, tags 1–8) and 8, 9 (slice, tags 1–16) with r.
P2_PARAMS = (6, 7, 8, 9)
P2_OFFSETS = (0xd0, 0xe0, 0xf0, 0x100)
P2_TAGS = (8, 8, 16, 16)
P2_RADICES = tuple(129 + tags for tags in P2_TAGS)   # 137, 137, 145, 145
P2_STATES = P2_RADICES[0] * P2_RADICES[1] * P2_RADICES[2] * P2_RADICES[3]   # 394,618,225
P2_LIMIT = 5 * P2_STATES
# Step-state kinds, numbered as the firmware's page editor numbers them.
PREDICTABILITY, ECHO_OFF, HITS, BAR_EXCLUDED = 0, 1, 2, 3
STATE_TOP = {PREDICTABILITY: len(INTERNAL_PREDICTABILITY_MASKS) - 1, ECHO_OFF: 1, HITS: 4, BAR_EXCLUDED: 1}
# Echo spacing of 0xa26+part bits 3–5, as a duration in steps.
LMX3_SPACING_STEPS = (Fraction(1, 2), Fraction(1), Fraction(2), Fraction(3), Fraction(4),
                      Fraction(6), Fraction(8), Fraction(16))
LMX3_SPACING_NAMES = ('1/32', '1/16', '1/8', '1/8.', '1/4', '1/4.', '1/2', '1 bar')
LMX5_SPACING_STEPS = tuple(Fraction(sixths, 6) for sixths in (3, 4, 6, 8, 12, 18, 24, 48))
LMX5_SPACING_NAMES = ('1/32', '1/16t', '1/16', '1/8t', '1/8', '1/8.', '1/4', '1/2')
# Old index -> new index of the same duration; old 1/4. and one bar have none.
LMX3_TO_LMX5_SPACING = {old: LMX5_SPACING_STEPS.index(steps)
                        for old, steps in enumerate(LMX3_SPACING_STEPS) if steps in LMX5_SPACING_STEPS}
LMX5_TO_LMX3_SPACING = {new: old for old, new in LMX3_TO_LMX5_SPACING.items()}
# LMX6 P1 holds the Echo state e (0–6), P2 the bar B and the hits r (x2 = B + 2*r).
LMX6_P1_LIMIT = 7 * PACKED_LIMIT
LMX6_P2_LIMIT = 10 * P2_STATES
# LMX6 step-state kind of the Echo state e, numbered as the page editor numbers it.
ECHO = 1
LMX6_STATE_TOP = {PREDICTABILITY: len(INTERNAL_PREDICTABILITY_MASKS) - 1, ECHO: 6, HITS: 4, BAR_EXCLUDED: 1}
ECHO_NAMES = ('A.--', 'OFF', 'b.--', 'b.01', 'b.02', 'b.03', 'b.04')   # panel word of each e
ECHO_KNOB = (1, 0, 2, 3, 4, 5, 6)   # knob position 0–6 -> e
SPACING_B_OFFSET = 0x3b
# Spacing A (0xa26+part bits 3–5) and B (0x3b bits 0–2) share the LMX5 table.
LMX6_SPACING_STEPS = LMX5_SPACING_STEPS
LMX6_SPACING_NAMES = LMX5_SPACING_NAMES


def _part(part):
    if type(part) is not int or not 1 <= part <= 10:
        raise ValueError('Pattern part must be 1–10')
    return (part - 1) * 256


def _step(step):
    if type(step) is not int or not 1 <= step <= 16:
        raise ValueError('Pattern step must be 1–16')
    return step - 1


def _require_xl(pattern, marker=None):
    if not isinstance(pattern, Pattern) or not pattern.initialized:
        raise ValueError('An initialized extension-format pattern is required')
    actual = pattern.data[MAGIC_OFFSET:MAGIC_OFFSET + 4]
    if actual not in ((marker,) if marker is not None else (MAGIC, INTERNAL_MAGIC, LMX5_MAGIC, LMX6_MAGIC)):
        expected = marker.decode() if marker is not None else 'LMX6, LMX2, LMX3 or LMX5'
        raise ValueError(f'{expected} is required; pattern formats are not converted implicitly')
    return actual


def _joint(raw, base, step):
    return (raw[base+0xa0+step] | raw[base+0xb0+step]<<8 | raw[base+0x110+step]<<16 |
            ((raw[base+PREDICTABILITY_OFFSETS[step>>2]]>>(2*(step&3)))&3)<<24)


def _code(raw, base, step):
    return raw[base + 0xa0 + step] | raw[base + 0xb0 + step] << 8 | (raw[base + 0x110 + step] & 63) << 16


def _put(raw, base, step, code):
    raw[base + 0xa0 + step] = code & 255
    raw[base + 0xb0 + step] = (code >> 8) & 255
    index = base + 0x110 + step
    raw[index] = (raw[index] & 192) | (code >> 16)


def _mode(raw, base, step):
    return ((raw[base + PREDICTABILITY_OFFSETS[step >> 2]] >> (2 * (step & 3))) & 3) | ((raw[base + 0x110 + step] >> 6) << 2)


def _put_joint(raw, base, step, number):
    """Write a 26-bit LMX3/LMX5 triplet code (three rows and two field bits)."""
    raw[base + 0xa0 + step] = number & 255
    raw[base + 0xb0 + step] = (number >> 8) & 255
    raw[base + 0x110 + step] = (number >> 16) & 255
    offset, shift = base + PREDICTABILITY_OFFSETS[step >> 2], 2 * (step & 3)
    raw[offset] = (raw[offset] & ~(3 << shift)) | ((number >> 24) << shift)


def _p1(raw, base, step):
    return raw[base + 0x40 + step] | raw[base + 0x60 + step] << 8 | raw[base + 0xc0 + step] << 16


def _put_p1(raw, base, step, number):
    raw[base + 0x40 + step] = number & 255
    raw[base + 0x60 + step] = (number >> 8) & 255
    raw[base + 0xc0 + step] = number >> 16


def _p2(raw, base, step):
    return sum(raw[base + offset + step] << (8 * index) for index, offset in enumerate(P2_OFFSETS))


def _put_p2(raw, base, step, number):
    for index, offset in enumerate(P2_OFFSETS):
        raw[base + offset + step] = (number >> (8 * index)) & 255


def _p1_lanes(number):
    motion = number % PACKED_LIMIT
    return [motion % RADIX, motion // RADIX % RADIX, motion // (RADIX * RADIX)], number // PACKED_LIMIT


def _p2_lanes(number):
    motion, lanes = number % P2_STATES, []
    for radix in P2_RADICES:
        lanes.append(motion % radix)
        motion //= radix
    return lanes, number // P2_STATES


def _p1_number(lanes, x1):
    return lanes[0] + RADIX * lanes[1] + RADIX * RADIX * lanes[2] + PACKED_LIMIT * x1


def _p2_number(lanes, r):
    number, weight = 0, 1
    for index, radix in zip(lanes, P2_RADICES):
        number += index * weight
        weight *= radix
    return number + P2_STATES * r


def _lane_index(param, raw_value):
    """Lane index of a motion cell of an LMX5 packed parameter, None if not representable."""
    tags = P2_TAGS[P2_PARAMS.index(param)] if param in P2_PARAMS else 0
    if raw_value == 0 or 1 <= raw_value <= tags:
        return raw_value
    if 128 <= raw_value <= 255:
        return raw_value - 127 + tags
    return None


def _lane_raw(param, index):
    tags = P2_TAGS[P2_PARAMS.index(param)] if param in P2_PARAMS else 0
    return index if index <= tags else index + 127 - tags


def lmx5_issues(pattern):
    """Every invalid code and nonzero reserved byte of an LMX5 payload, in part/step order."""
    _require_xl(pattern, LMX5_MAGIC)
    raw, issues = pattern.data, []
    for part in range(10):
        base = part * 256
        for step in range(16):
            where = dict(part=part + 1, step=step + 1)
            if _joint(raw, base, step) >= JOINT_LIMIT:
                issues.append(dict(kind='invalid_lmx3_triplet', **where,
                                   message=f'part {part + 1}, step {step + 1}: invalid joint motion/Predictability code'))
            if _p1(raw, base, step) >= P1_LIMIT:
                issues.append(dict(kind='invalid_p1_code', **where,
                                   message=f'part {part + 1}, step {step + 1}: invalid level/pan/pitch EG int, Echo and bar code'))
            if _p2(raw, base, step) >= P2_LIMIT:
                issues.append(dict(kind='invalid_p2_code', **where,
                                   message=f'part {part + 1}, step {step + 1}: invalid EG/slice motion and Ratchet code'))
        if raw[base + 0x3b]:
            issues.append(dict(kind='reserved_0x3b', part=part + 1, value=raw[base + 0x3b],
                               message=f'part {part + 1}: reserved LMX5 byte 0x3b is not zero'))
    return issues


def lmx2_issues(pattern):
    """Every invalid Predictability mode and packed motion code of an LMX2 payload, in part/step order."""
    _require_xl(pattern, MAGIC)
    raw, issues = pattern.data, []
    for part in range(10):
        base = part * 256
        for step in range(16):
            where = dict(part=part + 1, step=step + 1)
            if _mode(raw, base, step) >= len(PREDICTABILITY_MASKS):
                issues.append(dict(kind='invalid_lmx2_mode', **where,
                                   message=f'part {part + 1}, step {step + 1}: invalid LMX2 Predictability mode'))
            if _code(raw, base, step) >= PACKED_LIMIT:
                issues.append(dict(kind='invalid_lmx2_motion', **where,
                                   message=f'part {part + 1}, step {step + 1}: invalid LMX2 packed motion code'))
    return issues


def validate_lmx2(pattern):
    """Reject impossible packed cells before any device write."""
    issues = lmx2_issues(pattern)
    if issues:
        first = issues[0]
        what = 'Predictability mode' if first['kind'] == 'invalid_lmx2_mode' else 'packed motion'
        raise ValueError(f'Invalid {what} at part {first["part"]}, step {first["step"]}')
    return pattern


def validate_lmx3(pattern):
    """All 26 bits jointly store motion + mode*129^3; unused codes fail closed."""
    _require_xl(pattern, INTERNAL_MAGIC)
    for part in range(10):
        for step in range(16):
            if _joint(pattern.data, part*256, step) >= len(INTERNAL_PREDICTABILITY_MASKS)*PACKED_LIMIT:
                raise ValueError(f'Invalid LMX3 joint motion/Predictability at part {part+1}, step {step+1}')
    return pattern


def validate_lmx5(pattern):
    """All codes in range and byte 0x3b reserved; unused codes fail closed."""
    issues = lmx5_issues(pattern)
    if issues:
        raise ValueError('Invalid LMX5 pattern at ' + issues[0]['message'])
    return pattern


def echo_knob_position(e):
    """Knob position 0–6 of an LMX6 Echo state (the map is its own inverse): OFF 0, A.-- 1, then e."""
    return 1 - e if e < 2 else e


def lmx6_issues(pattern):
    """Every invalid code and nonzero high bit of byte 0x3b of an LMX6 payload, in part/step order."""
    _require_xl(pattern, LMX6_MAGIC)
    raw, issues = pattern.data, []
    for part in range(10):
        base = part * 256
        for step in range(16):
            where = dict(part=part + 1, step=step + 1)
            if _joint(raw, base, step) >= JOINT_LIMIT:
                issues.append(dict(kind='invalid_lmx3_triplet', **where,
                                   message=f'part {part + 1}, step {step + 1}: invalid joint motion/Predictability code'))
            if _p1(raw, base, step) >= LMX6_P1_LIMIT:
                issues.append(dict(kind='invalid_p1_code', **where,
                                   message=f'part {part + 1}, step {step + 1}: invalid level/pan/pitch EG int and Echo code'))
            if _p2(raw, base, step) >= LMX6_P2_LIMIT:
                issues.append(dict(kind='invalid_p2_code', **where,
                                   message=f'part {part + 1}, step {step + 1}: invalid EG/slice motion, Ratchet and bar code'))
        if raw[base + SPACING_B_OFFSET] & 0xf8:
            issues.append(dict(kind='spacing_b_high_bits', part=part + 1, value=raw[base + SPACING_B_OFFSET],
                               message=f'part {part + 1}: bits 3–7 of the spacing B byte 0x3b are not zero'))
    return issues


def validate_lmx6(pattern):
    """All codes in range and bits 3–7 of byte 0x3b zero; unused codes fail closed."""
    issues = lmx6_issues(pattern)
    if issues:
        raise ValueError('Invalid LMX6 pattern at ' + issues[0]['message'])
    return pattern


def validate_xl(pattern):
    """Validate an LMX2, LMX3, LMX5 or LMX6 payload against its own marker."""
    marker = _require_xl(pattern)
    if marker == LMX6_MAGIC:
        return validate_lmx6(pattern)
    if marker == LMX5_MAGIC:
        return validate_lmx5(pattern)
    return validate_lmx3(pattern) if marker == INTERNAL_MAGIC else validate_lmx2(pattern)


def native_lmx5_issues(pattern):
    """Cells that keep DataBeat OS 1.1 from formatting a native pattern at first use.

    The firmware packs rows 6, 7, 13 (triplet), 0, 2, 8 (P1) and 9–12 (P2) when
    every cell can be represented; otherwise the pattern stays unformatted.
    Returns (part, step, row, value) tuples, numbered from 1 for parts and steps.
    """
    issues = []
    for part in range(10):
        base = part * 256
        for step in range(16):
            for row in (6, 7, 13, 0, 2, 8, 9, 10, 11, 12):
                value = pattern.data[base + 0x40 + 16 * row + step]
                param = {9: 6, 10: 7, 11: 8, 12: 9}.get(row, 0)
                if _lane_index(param, value) is None:
                    issues.append((part + 1, step + 1, row, value))
    return issues


def for_firmware(pattern, firmware):
    """Validate the selected destination without converting extension formats."""
    if firmware == 'lumon-xl':
        return convert_native(pattern)
    if firmware == 'lumon-xl-internal':
        if pattern.firmware == 'pajen7':
            convert_native(pattern)  # validate native cells; firmware initializes its own format
            return pattern           # preserve the archived native payload exactly
        return validate_lmx3(pattern)
    if firmware == LMX5_PROFILE:
        if pattern.firmware == 'pajen7':
            issues = native_lmx5_issues(pattern)
            if issues:
                part, step, row, value = issues[0]
                raise ValueError(f'Native motion at part {part}, step {step} (row {row}, value {value}) '
                                 'cannot be formatted by DataBeat OS 1.1; original retained')
            return pattern           # the firmware formats it at first use
        return validate_lmx5(pattern)
    if firmware == LMX6_PROFILE:
        if pattern.firmware == 'pajen7':
            # LMX6 packs the same rows with the same tags as LMX5 (extras 0: A.--,
            # r 0, B 0; spacing B 1/32), so the same cells keep it unformatted.
            issues = native_lmx5_issues(pattern)
            if issues:
                part, step, row, value = issues[0]
                raise ValueError(f'Native motion at part {part}, step {step} (row {row}, value {value}) '
                                 'cannot be formatted by DataBeat OS 1.1 (LMX6); original retained')
            return pattern           # the firmware formats it at first use
        return validate_lmx6(pattern)
    raise ValueError('Unknown pattern format profile')


def predictability(pattern, part):
    marker = _require_xl(pattern)
    base = _part(part)
    internal = marker in (INTERNAL_MAGIC, LMX5_MAGIC, LMX6_MAGIC)
    result = tuple((_joint(pattern.data, base, step)//PACKED_LIMIT if internal else _mode(pattern.data, base, step)) for step in range(16))
    if any(mode >= len(INTERNAL_PREDICTABILITY_MASKS if internal else PREDICTABILITY_MASKS) for mode in result):
        raise ValueError('Invalid Predictability mode')
    return result


def set_predictability(pattern, part, values):
    """Set a complete part's IDs while preserving all ordinary motion cells."""
    validate_lmx2(pattern)
    base = _part(part)
    if not isinstance(values, (tuple, list)) or len(values) != 16 or any(type(mode) is not int or not 0 <= mode < len(PREDICTABILITY_MASKS) for mode in values):
        raise ValueError('Predictability requires sixteen mode IDs from 0 (ALL) to 15')
    raw = bytearray(pattern.data)
    for step, mode in enumerate(values):
        index = base + PREDICTABILITY_OFFSETS[step >> 2]
        shift = 2 * (step & 3)
        raw[index] = (raw[index] & ~(3 << shift)) | ((mode & 3) << shift)
        index = base + 0x110 + step
        raw[index] = (raw[index] & 63) | ((mode >> 2) << 6)
    return Pattern(pattern.slot, bytes(raw))


def motion_value(pattern, part, step, param):
    """Read one original primary raw motion cell; paired secondary rows remain raw."""
    marker = _require_xl(pattern)
    base, step = _part(part), _step(step)
    if type(param) is not int or not 0 <= param <= 10:
        raise ValueError('Motion parameter must be 0–10')
    if marker == LMX5_MAGIC and param in P1_PARAMS:
        number = _p1(pattern.data, base, step)
        if number >= P1_LIMIT:
            raise ValueError('Invalid LMX5 P1 code (level, pan, pitch EG int, Echo and bar)')
        return _lane_raw(param, _p1_lanes(number)[0][P1_PARAMS.index(param)])
    if marker == LMX5_MAGIC and param in P2_PARAMS:
        number = _p2(pattern.data, base, step)
        if number >= P2_LIMIT:
            raise ValueError('Invalid LMX5 P2 code (EG/slice motion and Ratchet)')
        return _lane_raw(param, _p2_lanes(number)[0][P2_PARAMS.index(param)])
    if marker == LMX6_MAGIC and param in P1_PARAMS:
        number = _p1(pattern.data, base, step)
        if number >= LMX6_P1_LIMIT:
            raise ValueError('Invalid LMX6 P1 code (level, pan, pitch EG int and Echo)')
        return _lane_raw(param, _p1_lanes(number)[0][P1_PARAMS.index(param)])
    if marker == LMX6_MAGIC and param in P2_PARAMS:
        number = _p2(pattern.data, base, step)
        if number >= LMX6_P2_LIMIT:
            raise ValueError('Invalid LMX6 P2 code (EG/slice motion, Ratchet and bar)')
        return _lane_raw(param, _p2_lanes(number)[0][P2_PARAMS.index(param)])
    if param not in PACKED_PARAMS:
        return pattern.data[base + 0x40 + 16 * MOTION_ROWS[param] + step]
    internal = marker in (INTERNAL_MAGIC, LMX5_MAGIC, LMX6_MAGIC)
    code = _joint(pattern.data, base, step) if internal else _code(pattern.data, base, step)
    if internal:
        if code >= len(INTERNAL_PREDICTABILITY_MASKS)*PACKED_LIMIT:
            raise ValueError(f'Invalid {marker.decode()} joint motion/Predictability')
        code %= PACKED_LIMIT
    if code >= PACKED_LIMIT:
        raise ValueError('Invalid packed motion')
    index = (code // RADIX ** PACKED_PARAMS.index(param)) % RADIX
    return index + 127 if index else 0


def step_state(pattern, part, step, kind):
    """One LMX5 step state as the firmware reads it, closed values for invalid codes.

    PREDICTABILITY: mode 0–23 (24 = invalid code); ECHO_OFF: 1 when the step's
    note makes no echo; HITS: 0 as the part, 1–4 own hits; BAR_EXCLUDED: B of the
    step, i.e. the part is excluded in bar ``step`` of 16.
    """
    _require_xl(pattern, LMX5_MAGIC)
    base, index = _part(part), _step(step)
    raw = pattern.data
    if kind == PREDICTABILITY:
        number = _joint(raw, base, index)
        return number // PACKED_LIMIT if number < JOINT_LIMIT else len(INTERNAL_PREDICTABILITY_MASKS)
    if kind in (ECHO_OFF, BAR_EXCLUDED):
        number = _p1(raw, base, index)
        if number >= P1_LIMIT:
            return 1
        x1 = number // PACKED_LIMIT
        return x1 & 1 if kind == ECHO_OFF else x1 >> 1
    if kind == HITS:
        number = _p2(raw, base, index)
        return number // P2_STATES if number < P2_LIMIT else 1
    raise ValueError('Step state kind must be 0 (Predictability), 1 (Echo off), 2 (hits) or 3 (bar excluded)')


def lmx6_step_state(pattern, part, step, kind):
    """One LMX6 step state as the firmware reads it, closed values for invalid codes.

    PREDICTABILITY: mode 0–23 (24 = invalid code); ECHO: the Echo state e 0–6
    (ECHO_NAMES; an invalid P1 reads 1, OFF); HITS: 0 as the part, 1–4 own hits;
    BAR_EXCLUDED: B of the step, i.e. the part is excluded in bar ``step`` of 16
    (an invalid P2 reads one hit and excluded).
    """
    _require_xl(pattern, LMX6_MAGIC)
    base, index = _part(part), _step(step)
    raw = pattern.data
    if kind == PREDICTABILITY:
        number = _joint(raw, base, index)
        return number // PACKED_LIMIT if number < JOINT_LIMIT else len(INTERNAL_PREDICTABILITY_MASKS)
    if kind == ECHO:
        number = _p1(raw, base, index)
        return number // PACKED_LIMIT if number < LMX6_P1_LIMIT else 1
    if kind in (HITS, BAR_EXCLUDED):
        number = _p2(raw, base, index)
        if number >= LMX6_P2_LIMIT:
            return 1
        x2 = number // P2_STATES
        return x2 >> 1 if kind == HITS else x2 & 1
    raise ValueError('Step state kind must be 0 (Predictability), 1 (Echo state), 2 (hits) or 3 (bar excluded)')


def bar_filter(pattern, part):
    """Sixteen booleans: True when the part plays in logical bar 1–16.

    LMX2 stores four bars and LMX3 eight (later bars repeat them); LMX5 and LMX6
    store sixteen independent bars, one per step code (an invalid code reads excluded).
    """
    marker = _require_xl(pattern)
    base = _part(part)
    if marker == LMX5_MAGIC:
        return tuple(not step_state(pattern, part, bar, BAR_EXCLUDED) for bar in range(1, 17))
    if marker == LMX6_MAGIC:
        return tuple(not lmx6_step_state(pattern, part, bar, BAR_EXCLUDED) for bar in range(1, 17))
    excluded = pattern.data[base + 0x3b]
    period = 8 if marker == INTERNAL_MAGIC else 4
    return tuple(not (excluded >> (bar % period)) & 1 for bar in range(16))


def step_echo(pattern, part):
    """Sixteen booleans: True when the part's Echo acts on the step's note.

    Before LMX5 Echo acts on every step; in LMX5 the step's E bit turns it off
    for that note only (an invalid code reads off). In LMX6 every Echo state but
    OFF acts; step_echo_states and effective_echo_ratchet tell how.
    """
    marker = _require_xl(pattern)
    _part(part)
    if marker == LMX6_MAGIC:
        return tuple(state != 1 for state in step_echo_states(pattern, part))
    if marker != LMX5_MAGIC:
        return (True,) * 16
    return tuple(not step_state(pattern, part, step, ECHO_OFF) for step in range(1, 17))


def step_echo_states(pattern, part):
    """Sixteen LMX6 Echo states e 0–6 (ECHO_NAMES gives the panel word); an invalid code reads OFF."""
    _require_xl(pattern, LMX6_MAGIC)
    _part(part)
    return tuple(lmx6_step_state(pattern, part, step, ECHO) for step in range(1, 17))


def step_hits(pattern, part):
    """Sixteen Ratchet states: 0 = the part's ratchet, 1–4 = the step's own hits.

    Before LMX5 every step follows the part (0); an invalid LMX5 or LMX6 code reads one hit.
    """
    marker = _require_xl(pattern)
    _part(part)
    if marker == LMX6_MAGIC:
        return tuple(lmx6_step_state(pattern, part, step, HITS) for step in range(1, 17))
    if marker != LMX5_MAGIC:
        return (0,) * 16
    return tuple(step_state(pattern, part, step, HITS) for step in range(1, 17))


def echo_ratchet(pattern, part):
    """The part's Echo and Ratchet settings (byte 0xa26+part) of an LMX3, LMX5 or LMX6 pattern.

    ``echoes`` is the count that acts (0–4), ``spacing`` the pad index 0–7 of the
    format's own table with its ``spacing_name`` and duration ``spacing_steps``,
    ``hits`` the part's Ratchet (1–4). LMX6 adds spacing B (byte 0x3b bits 0–2):
    ``spacing_b``, ``spacing_b_name`` and ``spacing_b_steps``.
    """
    marker = _require_xl(pattern)
    if marker not in (INTERNAL_MAGIC, LMX5_MAGIC, LMX6_MAGIC):
        raise ValueError('Echo and Ratchet are read from LMX3, LMX5 or LMX6 patterns')
    value = pattern.data[0xa26 + _part(part) // 256]
    spacing = (value >> 3) & 7
    lmx5 = marker in (LMX5_MAGIC, LMX6_MAGIC)
    settings = {'echoes': min(value & 7, 4), 'spacing': spacing,
                'spacing_name': (LMX5_SPACING_NAMES if lmx5 else LMX3_SPACING_NAMES)[spacing],
                'spacing_steps': (LMX5_SPACING_STEPS if lmx5 else LMX3_SPACING_STEPS)[spacing],
                'hits': (value >> 6) + 1}
    if marker == LMX6_MAGIC:
        b = pattern.data[_part(part) + SPACING_B_OFFSET] & 7
        settings.update(spacing_b=b, spacing_b_name=LMX6_SPACING_NAMES[b], spacing_b_steps=LMX6_SPACING_STEPS[b])
    return settings


def set_echo_spacing(pattern, part, spacing, spacing_b=None):
    """Set a part's Echo spacing A, and spacing B of an LMX6 pattern: pad index 0–7 of the format's table.

    Spacing A is bits 3–5 of byte 0xa26+part in LMX3, LMX5 and LMX6 (each in its
    own table); spacing B (``spacing_b``, None keeps it) is bits 0–2 of byte 0x3b
    of an LMX6 part. The echo count, the part's Ratchet and every other bit stay.
    Values out of range, or spacing B outside LMX6, are refused and no byte changes.
    """
    marker = _require_xl(pattern)
    if marker not in (INTERNAL_MAGIC, LMX5_MAGIC, LMX6_MAGIC):
        raise ValueError('Echo spacing is set in LMX3, LMX5 or LMX6 patterns')
    base = _part(part)
    for value in (spacing, spacing_b):
        if value is not None and (type(value) is not int or not 0 <= value <= 7):
            raise ValueError('Echo spacing must be a pad index from 0 to 7')
    if spacing_b is not None and marker != LMX6_MAGIC:
        raise ValueError('Spacing B exists only in LMX6 patterns')
    raw = bytearray(pattern.data)
    if spacing is not None:
        index = 0xa26 + part - 1
        raw[index] = (raw[index] & 0xc7) | (spacing << 3)
    if spacing_b is not None:
        raw[base + SPACING_B_OFFSET] = (raw[base + SPACING_B_OFFSET] & 0xf8) | spacing_b
    return Pattern(pattern.slot, bytes(raw))


def effective_echo_ratchet(pattern, part):
    """For each of the 16 steps: (echoes 0–4, spacing in steps, hits 1–4) acting on its note.

    In LMX6, A.-- plays the part's echoes at spacing A, OFF none, b.-- the part's
    echoes at spacing B and b.01–b.04 one to four echoes at spacing B, also when
    the part's count is 0.
    """
    settings = echo_ratchet(pattern, part)
    hits = step_hits(pattern, part)
    if 'spacing_b' in settings:
        result = []
        for state, own in zip(step_echo_states(pattern, part), hits):
            count = 0 if state == 1 else settings['echoes'] if state in (0, 2) else state - 2
            spacing = settings['spacing_b_steps'] if state >= 2 else settings['spacing_steps']
            result.append((count, spacing, own or settings['hits']))
        return tuple(result)
    echoes = step_echo(pattern, part)
    return tuple((settings['echoes'] if echo else 0, settings['spacing_steps'], own or settings['hits'])
                 for echo, own in zip(echoes, hits))


def microtiming(pattern, part):
    """Read effective LMX2/LMX3/LMX5/LMX6 timing; format and validity are never inferred."""
    _require_xl(pattern)
    base = _part(part)
    index = part - 1
    valid = struct.unpack_from('<H', pattern.data, 0xa30)[0]
    if not valid & (1 << index):
        return (0,) * 16
    plane = struct.unpack_from('<H', pattern.data, 12 + index * 2)[0]
    result = []
    for offset in MICRO_OFFSETS:
        byte = pattern.data[base + offset]
        for nibble in (byte & 15, byte >> 4):
            code = nibble | (((plane >> len(result)) & 1) << 4)
            result.append(max(-15, code - 32 if code >= 16 else code))
    return tuple(result)


def set_motion_value(pattern, part, step, param, raw_value):
    """Write a primary raw cell; paired secondary rows and format flags stay intact.

    The three packed ordinary parameters require absent 0 or present 128–255.
    Other rows retain their native byte representation, including low SPEED
    values and musical-EG/slice tags when enabled by their separate flags.
    """
    validate_lmx2(pattern)
    base, step = _part(part), _step(step)
    if type(param) is not int or not 0 <= param <= 10:
        raise ValueError('Motion parameter must be 0–10')
    if type(raw_value) is not int or not 0 <= raw_value <= 255:
        raise ValueError('Motion raw value must be an integer byte from 0 to 255')
    if param in PACKED_PARAMS and raw_value != 0 and raw_value < 128:
        raise ValueError('Motion raw value must be absent (0), or present (128–255)')
    raw = bytearray(pattern.data)
    if param not in PACKED_PARAMS:
        raw[base + 0x40 + 16 * MOTION_ROWS[param] + step] = raw_value
    else:
        divisor = RADIX ** PACKED_PARAMS.index(param)
        code = _code(raw, base, step)
        old = (code // divisor) % RADIX
        new = raw_value - 127 if raw_value else 0
        _put(raw, base, step, code + (new - old) * divisor)
    return Pattern(pattern.slot, bytes(raw))


def _check_byte(raw_value):
    if type(raw_value) is not int or not 0 <= raw_value <= 255:
        raise ValueError('Motion raw value must be an integer byte from 0 to 255')


def set_lmx5_motion(pattern, part, step, param, raw_value):
    """Write one decoded motion cell of an LMX5 pattern through its packed code.

    Parameters 0, 1, 5 go through P1 and 6–9 through P2 (EG tags 1–8, slice tags
    1–16), 3, 4, 10 through the LMX3 triplet; 2 stays a raw byte. Step states and
    neighbouring lanes are kept. A cell that cannot be represented, or a code that
    is already invalid, is refused and no byte changes.
    """
    _require_xl(pattern, LMX5_MAGIC)
    base, index = _part(part), _step(step)
    if type(param) is not int or not 0 <= param <= 10:
        raise ValueError('Motion parameter must be 0–10')
    _check_byte(raw_value)
    raw = bytearray(pattern.data)
    if param in P1_PARAMS or param in P2_PARAMS or param in PACKED_PARAMS:
        lane = _lane_index(param, raw_value)
        if lane is None:
            raise ValueError(f'Motion value {raw_value} of parameter {param} cannot be represented in LMX5')
        if param in P1_PARAMS:
            number = _p1(raw, base, index)
            if number >= P1_LIMIT:
                raise ValueError('Invalid LMX5 P1 code; the step is left unchanged')
            lanes, x1 = _p1_lanes(number)
            lanes[P1_PARAMS.index(param)] = lane
            _put_p1(raw, base, index, _p1_number(lanes, x1))
        elif param in P2_PARAMS:
            number = _p2(raw, base, index)
            if number >= P2_LIMIT:
                raise ValueError('Invalid LMX5 P2 code; the step is left unchanged')
            lanes, r = _p2_lanes(number)
            lanes[P2_PARAMS.index(param)] = lane
            _put_p2(raw, base, index, _p2_number(lanes, r))
        else:
            number = _joint(raw, base, index)
            if number >= JOINT_LIMIT:
                raise ValueError('Invalid LMX5 joint motion/Predictability code; the step is left unchanged')
            divisor = RADIX ** PACKED_PARAMS.index(param)
            old = (number % PACKED_LIMIT) // divisor % RADIX
            _put_joint(raw, base, index, number + (lane - old) * divisor)
    else:
        raw[base + 0x40 + 16 * MOTION_ROWS[param] + index] = raw_value
    return Pattern(pattern.slot, bytes(raw))


def set_step_state(pattern, part, step, kind, value):
    """Set one LMX5 step state; out-of-range values and invalid codes are refused.

    PREDICTABILITY 0–23, ECHO_OFF 0–1, HITS 0 (as the part) to 4, BAR_EXCLUDED 0–1
    (B of the step: the part in bar ``step`` of 16). Motion lanes are kept.
    """
    _require_xl(pattern, LMX5_MAGIC)
    base, index = _part(part), _step(step)
    if kind not in STATE_TOP:
        raise ValueError('Step state kind must be 0 (Predictability), 1 (Echo off), 2 (hits) or 3 (bar excluded)')
    if type(value) is not int or not 0 <= value <= STATE_TOP[kind]:
        raise ValueError(f'Step state {kind} must be an integer from 0 to {STATE_TOP[kind]}')
    raw = bytearray(pattern.data)
    if kind == PREDICTABILITY:
        number = _joint(raw, base, index)
        if number >= JOINT_LIMIT:
            raise ValueError('Invalid LMX5 joint motion/Predictability code; the step is left unchanged')
        _put_joint(raw, base, index, number % PACKED_LIMIT + PACKED_LIMIT * value)
    elif kind == HITS:
        number = _p2(raw, base, index)
        if number >= P2_LIMIT:
            raise ValueError('Invalid LMX5 P2 code; the step is left unchanged')
        _put_p2(raw, base, index, number % P2_STATES + P2_STATES * value)
    else:
        number = _p1(raw, base, index)
        if number >= P1_LIMIT:
            raise ValueError('Invalid LMX5 P1 code; the step is left unchanged')
        x1 = number // PACKED_LIMIT
        x1 = (x1 & 2) | value if kind == ECHO_OFF else (x1 & 1) | (value << 1)
        _put_p1(raw, base, index, number % PACKED_LIMIT + PACKED_LIMIT * x1)
    return Pattern(pattern.slot, bytes(raw))


def toggle_bar(pattern, part, bar):
    """Allow or exclude the part in logical bar 1–16 of an LMX5 pattern, as the bar page does."""
    return set_step_state(pattern, part, bar, BAR_EXCLUDED, 1 - step_state(pattern, part, bar, BAR_EXCLUDED))


def edit_steps(pattern, part, steps, kind, delta):
    """The page gesture on held steps: turn the encoder by ``delta`` (an integer).

    ECHO_OFF and BAR_EXCLUDED switch for an odd delta; PREDICTABILITY and HITS move
    from each step's own state, limited to their range; delta 0 changes nothing.
    A step whose code is invalid is left alone, as the firmware does.
    """
    _require_xl(pattern, LMX5_MAGIC)
    _part(part)
    if kind not in STATE_TOP:
        raise ValueError('Step state kind must be 0 (Predictability), 1 (Echo off), 2 (hits) or 3 (bar excluded)')
    if type(delta) is not int:
        raise ValueError('The encoder delta must be an integer')
    steps = sorted(set(steps))
    if any(type(step) is not int or not 1 <= step <= 16 for step in steps):
        raise ValueError('Pattern step must be 1–16')
    for step in steps if delta else ():
        value = step_state(pattern, part, step, kind)
        top = STATE_TOP[kind]
        new = (value + delta) & 1 if top == 1 else max(0, min(top, value + delta))
        try:
            pattern = set_step_state(pattern, part, step, kind, new)
        except ValueError:
            continue   # invalid code: the step keeps its bytes
    return pattern


def set_lmx6_motion(pattern, part, step, param, raw_value):
    """Write one decoded motion cell of an LMX6 pattern through its packed code.

    As set_lmx5_motion: parameters 0, 1, 5 go through P1 and 6–9 through P2 (EG
    tags 1–8, slice tags 1–16), 3, 4, 10 through the triplet; 2 stays a raw byte.
    Step states and neighbouring lanes are kept. A cell that cannot be
    represented, or a code that is already invalid, is refused and no byte changes.
    """
    _require_xl(pattern, LMX6_MAGIC)
    base, index = _part(part), _step(step)
    if type(param) is not int or not 0 <= param <= 10:
        raise ValueError('Motion parameter must be 0–10')
    _check_byte(raw_value)
    raw = bytearray(pattern.data)
    if param in P1_PARAMS or param in P2_PARAMS or param in PACKED_PARAMS:
        lane = _lane_index(param, raw_value)
        if lane is None:
            raise ValueError(f'Motion value {raw_value} of parameter {param} cannot be represented in LMX6')
        if param in P1_PARAMS:
            number = _p1(raw, base, index)
            if number >= LMX6_P1_LIMIT:
                raise ValueError('Invalid LMX6 P1 code; the step is left unchanged')
            lanes, e = _p1_lanes(number)
            lanes[P1_PARAMS.index(param)] = lane
            _put_p1(raw, base, index, _p1_number(lanes, e))
        elif param in P2_PARAMS:
            number = _p2(raw, base, index)
            if number >= LMX6_P2_LIMIT:
                raise ValueError('Invalid LMX6 P2 code; the step is left unchanged')
            lanes, x2 = _p2_lanes(number)
            lanes[P2_PARAMS.index(param)] = lane
            _put_p2(raw, base, index, _p2_number(lanes, x2))
        else:
            number = _joint(raw, base, index)
            if number >= JOINT_LIMIT:
                raise ValueError('Invalid LMX6 joint motion/Predictability code; the step is left unchanged')
            divisor = RADIX ** PACKED_PARAMS.index(param)
            old = (number % PACKED_LIMIT) // divisor % RADIX
            _put_joint(raw, base, index, number + (lane - old) * divisor)
    else:
        raw[base + 0x40 + 16 * MOTION_ROWS[param] + index] = raw_value
    return Pattern(pattern.slot, bytes(raw))


def set_lmx6_step_state(pattern, part, step, kind, value):
    """Set one LMX6 step state; out-of-range values and invalid codes are refused.

    PREDICTABILITY 0–23, ECHO 0–6 (ECHO_NAMES), HITS 0 (as the part) to 4,
    BAR_EXCLUDED 0–1 (B of the step: the part in bar ``step`` of 16). Motion lanes
    and the other state of the same code are kept.
    """
    _require_xl(pattern, LMX6_MAGIC)
    base, index = _part(part), _step(step)
    if kind not in LMX6_STATE_TOP:
        raise ValueError('Step state kind must be 0 (Predictability), 1 (Echo state), 2 (hits) or 3 (bar excluded)')
    if type(value) is not int or not 0 <= value <= LMX6_STATE_TOP[kind]:
        raise ValueError(f'Step state {kind} must be an integer from 0 to {LMX6_STATE_TOP[kind]}')
    raw = bytearray(pattern.data)
    if kind == PREDICTABILITY:
        number = _joint(raw, base, index)
        if number >= JOINT_LIMIT:
            raise ValueError('Invalid LMX6 joint motion/Predictability code; the step is left unchanged')
        _put_joint(raw, base, index, number % PACKED_LIMIT + PACKED_LIMIT * value)
    elif kind == ECHO:
        number = _p1(raw, base, index)
        if number >= LMX6_P1_LIMIT:
            raise ValueError('Invalid LMX6 P1 code; the step is left unchanged')
        _put_p1(raw, base, index, number % PACKED_LIMIT + PACKED_LIMIT * value)
    else:
        number = _p2(raw, base, index)
        if number >= LMX6_P2_LIMIT:
            raise ValueError('Invalid LMX6 P2 code; the step is left unchanged')
        x2 = number // P2_STATES
        x2 = (x2 & 1) | (value << 1) if kind == HITS else (x2 & ~1) | value
        _put_p2(raw, base, index, number % P2_STATES + P2_STATES * x2)
    return Pattern(pattern.slot, bytes(raw))


def lmx6_toggle_bar(pattern, part, bar):
    """Allow or exclude the part in logical bar 1–16 of an LMX6 pattern, as the bar page does."""
    return set_lmx6_step_state(pattern, part, bar, BAR_EXCLUDED,
                               1 - lmx6_step_state(pattern, part, bar, BAR_EXCLUDED))


def lmx6_edit_steps(pattern, part, steps, kind, delta):
    """The page gesture on held steps of an LMX6 pattern: turn the encoder by ``delta``.

    ECHO moves each step from its own state in knob order (OFF, A.--, b.--, b.01 …
    b.04) and stops at both ends; BAR_EXCLUDED switches for an odd delta;
    PREDICTABILITY and HITS move limited to their range; delta 0 changes nothing.
    A step whose code is invalid is left alone, as the firmware does.
    """
    _require_xl(pattern, LMX6_MAGIC)
    _part(part)
    if kind not in LMX6_STATE_TOP:
        raise ValueError('Step state kind must be 0 (Predictability), 1 (Echo state), 2 (hits) or 3 (bar excluded)')
    if type(delta) is not int:
        raise ValueError('The encoder delta must be an integer')
    steps = sorted(set(steps))
    if any(type(step) is not int or not 1 <= step <= 16 for step in steps):
        raise ValueError('Pattern step must be 1–16')
    top = LMX6_STATE_TOP[kind]
    for step in steps if delta else ():
        value = lmx6_step_state(pattern, part, step, kind)
        if kind == ECHO:
            new = ECHO_KNOB[max(0, min(len(ECHO_KNOB) - 1, echo_knob_position(value) + delta))]
        elif top == 1:
            new = (value + delta) & 1
        else:
            new = max(0, min(top, value + delta))
        try:
            pattern = set_lmx6_step_state(pattern, part, step, kind, new)
        except ValueError:
            continue   # invalid code: the step keeps its bytes
    return pattern


def set_microtiming(pattern, part, values):
    """Replace a part's offsets, touching only its timing fields and valid bit.

    The timing fields are the same in LMX2, LMX3, LMX5 and LMX6; the marker is kept.
    """
    validate_xl(pattern)
    base = _part(part)
    if not isinstance(values, (tuple, list)) or len(values) != 16 or any(type(value) is not int or not -15 <= value <= 15 for value in values):
        raise ValueError('Microtiming requires sixteen integer offsets from −15 to +15')
    raw = bytearray(pattern.data)
    for step, value in enumerate(values):
        index, shift = base + MICRO_OFFSETS[step >> 1], 4 * (step & 1)
        raw[index] = (raw[index] & ~(15 << shift)) | ((value & 15) << shift)
    struct.pack_into('<H', raw, 12 + 2 * (part - 1), sum(((value & 31) >> 4) << step for step, value in enumerate(values)))
    valid = struct.unpack_from('<H', raw, 0xa30)[0] | 1 << (part - 1)
    struct.pack_into('<H', raw, 0xa30, valid)
    return Pattern(pattern.slot, bytes(raw))


def convert_native(pattern):
    """Initialize native Korg padding and pack canonical motion without loss.

    Legacy extension signatures are refused. Native reserved extension bytes
    are initialized exactly as firmware does; notes, controls and ordinary
    motion survive unchanged in their decoded representation.
    """
    if not isinstance(pattern, Pattern) or not pattern.initialized:
        raise ValueError('Cannot convert an opaque/uninitialized pattern')
    marker = pattern.data[MAGIC_OFFSET:MAGIC_OFFSET + 4]
    if marker == MAGIC:
        return validate_lmx2(pattern)
    if marker.startswith((b'LUM', b'LMX')):
        raise ValueError('Legacy pattern format is unsupported; no implicit conversion to LMX2')
    for part in range(10):
        for step in range(16):
            for offset in (0xa0, 0xb0, 0x110):
                value = pattern.data[part * 256 + offset + step]
                if value != 0 and value < 128:
                    raise ValueError(f'Noncanonical native motion at part {part + 1}, step {step + 1}; original retained')
    raw = bytearray(pattern.data)
    for part in range(10):
        base = part * 256
        for step in range(16):
            values = [raw[base + offset + step] for offset in (0xa0, 0xb0, 0x110)]
            code = sum((value - 127 if value else 0) * RADIX ** index for index, value in enumerate(values))
            raw[base + 0x110 + step] = 0
            _put(raw, base, step, code)
        for offset in (*PREDICTABILITY_OFFSETS, 0x3b):
            raw[base + offset] = 0
    raw[12:32] = bytes(20)
    raw[0xa20:0xa3c] = bytes(28)
    raw[0xa20:0xa24] = MAGIC
    return Pattern(pattern.slot, bytes(raw))
