"""Exact single-pattern conversion between the LMX2, LMX3 and LMX5 extension formats, and to LMX6.

Technical helper of the shared backend: the groove editor uses it to give a
native pattern the DataBeat OS 1.0 pattern format (native → LMX2 packing →
LMX3), or a DataBeat OS 1.1 one (→ LMX5 → LMX6). VolcaStudio XL offers no
conversion command; bank-level conversion is an internal tool. A payload that
cannot be represented exactly is returned unchanged with its issues; nothing is
approximated.

LMX3 → LMX5 keeps the behaviour exactly: every step gets E 0 and r 0 ("as the
part") and B from the LMX3 filter of bars 1–8 repeated (bar k+1 = bit k mod 8
of 0x3b, which becomes 0); the level/pan/pitch EG int cells are packed into P1
and the EG/slice cells into P2 with their tags; the part's spacing index is
mapped to the new table entry of the same duration. Refused, with the list of
every part and cell: an invalid LMX3 code, a cell that LMX5 cannot represent,
and the old spacings dotted 1/4 and one bar, which have no equivalent.
LMX5 → LMX3 is possible only when every step is "as the part", bars 9–16
repeat bars 1–8 and no part uses a triplet spacing; otherwise refused.
Chains to and from LMX2 go through LMX3.

LMX5 → LMX6 keeps the sound exactly: every step keeps its Echo (E 0 → A.--,
E 1 → OFF), its Ratchet hits r and its bar B (x2 = B + 2*r); motion, the
triplet and every other byte stay; byte 0x3b, reserved (zero) in LMX5, becomes
spacing B equal to the part's spacing A, so a step later moved to b.-- keeps
its sound until another spacing B is chosen. Refused, with every part and
step: an invalid LMX5 code and a nonzero reserved byte 0x3b, whose value has no
meaning to carry over. LMX3 and LMX2 reach LMX6 through LMX5. No conversion
leaves LMX6: no format before it can hold its Echo states.
"""
from .pattern_format import (PACKED_LIMIT, PREDICTABILITY_MASKS,
    INTERNAL_PREDICTABILITY_MASKS, PREDICTABILITY_OFFSETS, JOINT_LIMIT, MOTION_ROWS,
    P1_PARAMS, P2_PARAMS, LMX3_SPACING_NAMES, LMX5_SPACING_NAMES, LMX3_TO_LMX5_SPACING,
    LMX5_TO_LMX3_SPACING, ECHO_OFF, HITS, BAR_EXCLUDED, _joint, _lane_index, _lane_raw,
    _p1_number, _p2_number, _put_p1, _put_p2, lmx5_issues, motion_value, predictability,
    step_state, validate_lmx2, validate_lmx3, validate_lmx5)
from .pattern_format import (P1_LIMIT, P2_LIMIT, P2_STATES, SPACING_B_OFFSET, _p1, _p2, validate_lmx6)
from .patterns import Pattern, FIRMWARE_FORMATS, LMX5_PROFILE, LMX6_PROFILE


def _issue(pattern, kind, message, **details):
    location = 'Current snapshot' if pattern.slot is None else f'Memory {pattern.slot + 1}'
    return dict(slot=pattern.slot, kind=kind, message=f'{location}: {message}', **details)


def _put(raw, base, step, motion, mode, internal):
    """Replace precisely the owned 26-bit field, retaining neighboring step bits."""
    offset = base + PREDICTABILITY_OFFSETS[step >> 2]
    shift = 2 * (step & 3)
    if internal:
        number = motion + mode * PACKED_LIMIT
        raw[base + 0xa0 + step] = number & 255
        raw[base + 0xb0 + step] = (number >> 8) & 255
        raw[base + 0x110 + step] = (number >> 16) & 255
        upper = number >> 24
    else:
        raw[base + 0xa0 + step] = motion & 255
        raw[base + 0xb0 + step] = (motion >> 8) & 255
        raw[base + 0x110 + step] = (motion >> 16) | ((mode >> 2) << 6)
        upper = mode & 3
    raw[offset] = (raw[offset] & ~(3 << shift)) | (upper << shift)


def _cell(pattern, part, step, param):
    return pattern.data[part * 256 + 0x40 + 16 * MOTION_ROWS[param] + step]


def _to_lmx5(pattern):
    """LMX3 → LMX5 with identical behaviour, or the source with every issue."""
    issues = []
    for part in range(10):
        base = part * 256
        for step in range(16):
            if _joint(pattern.data, base, step) >= JOINT_LIMIT:
                issues.append(_issue(pattern, 'invalid_lmx3_triplet',
                    f'part {part + 1}, step {step + 1}: invalid LMX3 joint motion/Predictability code',
                    part=part + 1, step=step + 1))
            for param in P1_PARAMS + P2_PARAMS:
                value = _cell(pattern, part, step, param)
                if _lane_index(param, value) is None:
                    kind = 'noncanonical_motion' if param in P1_PARAMS else 'unrepresentable_p2_cell'
                    allowed = '0 or 128–255' if param in P1_PARAMS else f'0, 1–{8 if param < 8 else 16} or 128–255'
                    issues.append(_issue(pattern, kind,
                        f'part {part + 1}, step {step + 1}: parameter {param} cell {value} is not {allowed}; LMX5 cannot represent it',
                        part=part + 1, step=step + 1, param=param, raw=value))
        spacing = (pattern.data[0xa26 + part] >> 3) & 7
        if spacing not in LMX3_TO_LMX5_SPACING:
            issues.append(_issue(pattern, 'spacing_without_equivalent',
                f'part {part + 1}: Echo spacing {LMX3_SPACING_NAMES[spacing]} has no equivalent in the LMX5 spacing table',
                part=part + 1, spacing=spacing))
    if issues:
        return pattern, issues
    raw = bytearray(pattern.data)
    for part in range(10):
        base = part * 256
        excluded = pattern.data[base + 0x3b]
        for step in range(16):
            lanes1 = [_lane_index(param, _cell(pattern, part, step, param)) for param in P1_PARAMS]
            lanes2 = [_lane_index(param, _cell(pattern, part, step, param)) for param in P2_PARAMS]
            bar = (excluded >> (step & 7)) & 1   # LMX3 bars 9–16 repeat bars 1–8
            _put_p1(raw, base, step, _p1_number(lanes1, 2 * bar))   # E 0
            _put_p2(raw, base, step, _p2_number(lanes2, 0))         # r 0: as the part
        raw[base + 0x3b] = 0
        value = pattern.data[0xa26 + part]
        raw[0xa26 + part] = (value & 0xc7) | (LMX3_TO_LMX5_SPACING[(value >> 3) & 7] << 3)
    raw[0xa20:0xa24] = FIRMWARE_FORMATS[LMX5_PROFILE]
    result = Pattern(pattern.slot, bytes(raw))
    validate_lmx5(result)
    return result, []


def _from_lmx5(pattern):
    """LMX5 → LMX3 when every step carries only LMX3 behaviour, or the source with every issue."""
    issues = [_issue(pattern, item['kind'], item['message'],
                     **{key: value for key, value in item.items() if key not in ('kind', 'message')})
              for item in lmx5_issues(pattern)]
    if issues:
        return pattern, issues
    for part in range(1, 11):
        for step in range(1, 17):
            if step_state(pattern, part, step, ECHO_OFF) or step_state(pattern, part, step, HITS):
                issues.append(_issue(pattern, 'step_state_set',
                    f'part {part}, step {step}: Echo off or own Ratchet hits on this step; LMX3 cannot represent it',
                    part=part, step=step))
        bars = [step_state(pattern, part, bar, BAR_EXCLUDED) for bar in range(1, 17)]
        if bars[8:] != bars[:8]:
            issues.append(_issue(pattern, 'bars_9_16_differ',
                f'part {part} has bars 9–16 different from bars 1–8; LMX3 repeats bars 1–8',
                part=part, bars=[1 - bit for bit in bars]))
        spacing = (pattern.data[0xa26 + part - 1] >> 3) & 7
        if spacing not in LMX5_TO_LMX3_SPACING:
            issues.append(_issue(pattern, 'spacing_without_lmx3_equivalent',
                f'part {part}: Echo spacing {LMX5_SPACING_NAMES[spacing]} has no LMX3 equivalent',
                part=part, spacing=spacing))
    if issues:
        return pattern, issues
    raw = bytearray(pattern.data)
    for part in range(10):
        base = part * 256
        for step in range(16):
            for param in P1_PARAMS + P2_PARAMS:
                raw[base + 0x40 + 16 * MOTION_ROWS[param] + step] = motion_value(pattern, part + 1, step + 1, param)
        raw[base + 0x3b] = sum(step_state(pattern, part + 1, bar + 1, BAR_EXCLUDED) << bar for bar in range(8))
        value = pattern.data[0xa26 + part]
        raw[0xa26 + part] = (value & 0xc7) | (LMX5_TO_LMX3_SPACING[(value >> 3) & 7] << 3)
    raw[0xa20:0xa24] = FIRMWARE_FORMATS['lumon-xl-internal']
    result = Pattern(pattern.slot, bytes(raw))
    validate_lmx3(result)
    return result, []


def convert_pattern(pattern, firmware):
    """Convert one LMX2/LMX3/LMX5 payload exactly (also to LMX6), or return it unchanged with the issues."""
    if pattern.firmware not in FIRMWARE_FORMATS:
        return pattern, [_issue(pattern, 'unsupported_source',
            f'{pattern.pattern_format} is retained unchanged; select only LMX2/LMX3/LMX5/LMX6 patterns for conversion')]
    if firmware not in FIRMWARE_FORMATS:
        raise ValueError('Unknown pattern format profile')
    if pattern.firmware == LMX6_PROFILE or firmware == LMX6_PROFILE:
        return _convert_lmx6(pattern, firmware)
    if pattern.firmware == LMX5_PROFILE or firmware == LMX5_PROFILE:
        return _convert_lmx5(pattern, firmware)
    validator = validate_lmx3 if pattern.pattern_format == 'LMX3' else validate_lmx2
    try:
        validator(pattern)
    except ValueError as exc:
        return pattern, [_issue(pattern, 'invalid_source', str(exc))]
    if pattern.firmware == firmware:
        return pattern, []

    internal = firmware == 'lumon-xl-internal'
    source_masks = PREDICTABILITY_MASKS if internal else INTERNAL_PREDICTABILITY_MASKS
    target_masks = INTERNAL_PREDICTABILITY_MASKS if internal else PREDICTABILITY_MASKS
    target_ids = {mask: mode for mode, mask in enumerate(target_masks)}
    issues, settings = [], []
    for part in range(10):
        excluded = pattern.data[part * 256 + 0x3b]
        if internal and excluded & 0xf0:
            issues.append(_issue(pattern, 'reserved_bar_bits',
                f'part {part + 1} has nonzero reserved LMX2 bar bits (0x{excluded:02x}); converting would discard them',
                part=part + 1, excluded=excluded))
        if not internal and (excluded & 15) != (excluded >> 4):
            issues.append(_issue(pattern, 'bar_filter',
                f'part {part + 1} has different bar filters in bars 1–4 and 5–8 (0x{excluded:02x}); LMX2 cannot represent both',
                part=part + 1, excluded=excluded))
        modes = predictability(pattern, part + 1)
        target_modes = []
        for step, mode in enumerate(modes):
            mask = source_masks[mode]
            if mask not in target_ids:
                issues.append(_issue(pattern, 'predictability_mask',
                    f'part {part + 1}, step {step + 1}: P.{mode:02d} mask 0x{mask:02x} has no exact LMX2 equivalent',
                    part=part + 1, step=step + 1, source_mode=mode, mask=mask))
            target_modes.append(target_ids.get(mask))
        settings.append((excluded, target_modes))
    if issues:
        return pattern, issues  # validation/representability precede every mutation

    raw = bytearray(pattern.data)
    for part, (excluded, modes) in enumerate(settings):
        base = part * 256
        raw[base + 0x3b] = excluded | (excluded << 4) if internal else excluded & 15
        for step, mode in enumerate(modes):
            cells = (motion_value(pattern, part + 1, step + 1, param) for param in (3, 4, 10))
            motion = sum((value - 127 if value else 0) * 129 ** index
                         for index, value in enumerate(cells))
            _put(raw, base, step, motion, mode, internal)
    raw[0xa20:0xa24] = FIRMWARE_FORMATS[firmware]
    result = Pattern(pattern.slot, bytes(raw))
    (validate_lmx3 if internal else validate_lmx2)(result)
    return result, []


def _convert_lmx5(pattern, firmware):
    """Conversions to and from LMX5; LMX2 goes through LMX3 in both directions."""
    if pattern.firmware == firmware:
        try:
            validate_lmx5(pattern)
        except ValueError as exc:
            return pattern, [_issue(pattern, 'invalid_source', str(exc))]
        return pattern, []
    if firmware == LMX5_PROFILE:
        middle, issues = (pattern, []) if pattern.firmware == 'lumon-xl-internal' else \
            convert_pattern(pattern, 'lumon-xl-internal')
        if issues:
            return pattern, issues
        converted, issues = _to_lmx5(middle)
        return (pattern, issues) if issues else (converted, [])
    middle, issues = _from_lmx5(pattern)
    if issues or firmware == 'lumon-xl-internal':
        return (pattern, issues) if issues else (middle, [])
    converted, issues = convert_pattern(middle, firmware)
    return (pattern, issues) if issues else (converted, [])


def _lmx5_to_lmx6(pattern):
    """LMX5 → LMX6 with identical sound and spacing B = spacing A, or the source with every issue."""
    raw, issues = pattern.data, []
    for part in range(10):
        base = part * 256
        if raw[base + SPACING_B_OFFSET]:
            issues.append(_issue(pattern, 'reserved_0x3b',
                f'part {part + 1}: reserved LMX5 byte 0x3b is {raw[base + SPACING_B_OFFSET]}, not zero; '
                'it has no meaning to carry into LMX6 spacing B',
                part=part + 1, value=raw[base + SPACING_B_OFFSET]))
        for step in range(16):
            for kind, invalid, what in (
                    ('invalid_lmx3_triplet', _joint(raw, base, step) >= JOINT_LIMIT, 'joint motion/Predictability'),
                    ('invalid_p1_code', _p1(raw, base, step) >= P1_LIMIT, 'level/pan/pitch EG int, Echo and bar'),
                    ('invalid_p2_code', _p2(raw, base, step) >= P2_LIMIT, 'EG/slice motion and Ratchet')):
                if invalid:
                    issues.append(_issue(pattern, kind,
                        f'part {part + 1}, step {step + 1}: invalid LMX5 {what} code; it reads closed on the Volca',
                        part=part + 1, step=step + 1))
    if issues:
        return pattern, issues
    out = bytearray(raw)
    for part in range(10):
        base = part * 256
        for step in range(16):
            p1, p2 = _p1(raw, base, step), _p2(raw, base, step)
            x1 = p1 // PACKED_LIMIT                # LMX5: E + 2*B
            e, b, r = x1 & 1, x1 >> 1, p2 // P2_STATES
            _put_p1(out, base, step, p1 % PACKED_LIMIT + PACKED_LIMIT * e)              # E 0 → A.--, 1 → OFF
            _put_p2(out, base, step, p2 % P2_STATES + P2_STATES * (b + 2 * r))
        out[base + SPACING_B_OFFSET] = (raw[0xa26 + part] >> 3) & 7                    # spacing B = spacing A
    out[0xa20:0xa24] = FIRMWARE_FORMATS[LMX6_PROFILE]
    result = Pattern(pattern.slot, bytes(out))
    validate_lmx6(result)
    return result, []


def _convert_lmx6(pattern, firmware):
    """Conversions to LMX6 (LMX3 and LMX2 through LMX5); none leaves LMX6."""
    if pattern.firmware == LMX6_PROFILE:
        if firmware != LMX6_PROFILE:
            return pattern, [_issue(pattern, 'no_conversion_from_lmx6',
                f'LMX6 cannot be converted to {FIRMWARE_FORMATS[firmware].decode()}: no earlier format holds its '
                'Echo states; the memory is retained unchanged. To return to an LMX5 firmware, restore the LMX5 '
                'backup made before the LMX6 flash')]
        try:
            validate_lmx6(pattern)
        except ValueError as exc:
            return pattern, [_issue(pattern, 'invalid_source', str(exc))]
        return pattern, []
    middle, issues = (pattern, []) if pattern.firmware == LMX5_PROFILE else convert_pattern(pattern, LMX5_PROFILE)
    if issues:
        return pattern, issues
    converted, issues = _lmx5_to_lmx6(middle)
    return (pattern, issues) if issues else (converted, [])
