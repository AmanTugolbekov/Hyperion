"""Checks frame.py against vectors.json, and the vectors against themselves.

    python3 reference/test_frame.py

No test framework: this has to run anywhere, including on a machine that has
nothing but a Python interpreter.
"""

import json
import os
import sys

import frame

HERE = os.path.dirname(os.path.abspath(__file__))

_failures = []
_checks = 0


def check(condition, what):
    global _checks
    _checks += 1
    if not condition:
        _failures.append(what)


def equal(got, want, what):
    check(got == want, f"{what}: got {got!r}, want {want!r}")


def load():
    with open(os.path.join(HERE, "vectors.json"), encoding="utf-8") as handle:
        return json.load(handle)


def test_axis_encoding(vectors):
    for case in vectors["axis_encoding"]:
        equal(frame.encode_axis(case["stick"]), case["wire"],
              f"axis {case['stick']}")
    for case in vectors["throttle_encoding"]:
        equal(frame.encode_throttle(case["stick"]), case["wire"],
              f"throttle {case['stick']}")

    # The properties the vectors are meant to pin down, stated outright.
    equal(frame.encode_axis(0.0), frame.AXIS_NEUTRAL, "centre is neutral")
    equal(frame.encode_throttle(0.5), frame.AXIS_NEUTRAL, "half throttle hovers")
    check(frame.encode_axis(-1.0) >= frame.AXIS_MIN, "axis never encodes to 0")
    check(frame.encode_throttle(0.0) >= frame.AXIS_MIN,
          "throttle never encodes to 0")
    equal(frame.encode_axis(0.0, trim=1.0), frame.AXIS_MAX, "trim saturates")


def test_legacy_frames(vectors):
    for case in vectors["legacy_frames"]:
        built = frame.encode_legacy(
            case["roll"], case["pitch"], case["throttle"], case["yaw"],
            case["flags"])
        equal(built.hex(), case["frame"], f"legacy encode: {case['name']}")

        fields = frame.decode_legacy(bytes.fromhex(case["frame"]))
        for key in ("roll", "pitch", "throttle", "yaw", "flags"):
            equal(fields[key], case[key], f"legacy decode {key}: {case['name']}")

        equal(len(built), frame.LEGACY_LENGTH, f"legacy length: {case['name']}")


def test_rejected_frames(vectors):
    global _checks
    for case in vectors["rejected_legacy_frames"]:
        raw = bytes.fromhex(case["frame"])
        try:
            frame.decode_legacy(raw)
        except frame.FrameError:
            continue
        _failures.append(f"accepted a frame it must reject: {case['name']}")
    _checks += len(vectors["rejected_legacy_frames"])


def test_donor_dialects(vectors):
    for case in vectors["gl_frames"]:
        built = frame.encode_gl(
            case["roll"], case["pitch"], case["throttle"], case["yaw"],
            case["flags1"], case["flags2"])
        equal(built.hex(), case["frame"], f"gl encode: {case['name']}")
        equal(len(built), frame.GL_LENGTH, f"gl length: {case['name']}")
        equal(built[2], 0x14, "gl length marker")

    for case in vectors["wifi8k_frames"]:
        built = frame.encode_wifi8k(
            case["roll"], case["pitch"], case["throttle"], case["yaw"],
            case["flags"])
        equal(built.hex(), case["frame"], f"wifi8k encode: {case['name']}")
        equal(len(built), frame.WIFI_8K_LENGTH, f"wifi8k length: {case['name']}")

    # The trap this dialect is famous for: flags must not reach the checksum.
    plain = frame.encode_wifi8k(128, 128, 128, 128, 0x00)
    flagged = frame.encode_wifi8k(128, 128, 128, 128, 0x40)
    equal(flagged[6], plain[6], "wifi8k checksum ignores the flags byte")


def test_checksums():
    # Stated independently of the vectors, so a wrong vector cannot hide a
    # wrong checksum.
    built = frame.encode_legacy(10, 20, 30, 40, 0x01)
    equal(built[7], 10 ^ 20 ^ 30 ^ 40 ^ 0x01, "legacy checksum covers 2..6")
    check(built[7] != (built[0] ^ built[1] ^ built[7]),
          "legacy checksum excludes the envelope")

    gl = frame.encode_gl(10, 20, 30, 40, 0x01, 0x02)
    equal(gl[19], 10 ^ 20 ^ 30 ^ 40 ^ 0x01 ^ 0x02, "gl checksum covers both flags")


def test_telemetry():
    short = frame.decode_telemetry(bytes([0x54, 0, 0, 0, 0]))
    equal(short["device_id"], 0x54, "device id")
    equal(short["battery_percent"], None, "short reply has no battery")
    equal(short["height_metres"], None, "short reply has no height")

    long_reply = bytearray(15)
    long_reply[0] = 0x54
    long_reply[5] = 73
    long_reply[8] = 25
    parsed = frame.decode_telemetry(bytes(long_reply))
    equal(parsed["battery_percent"], 73, "long reply battery")
    equal(parsed["height_metres"], 2.5, "long reply height in metres")

    # One byte short of the threshold: still nothing, not a fabricated value.
    nearly = frame.decode_telemetry(bytes(bytearray(14)))
    equal(nearly["battery_percent"], None, "14 bytes is still a short reply")

    buttons = bytearray(5)
    buttons[2] = 0x4D
    equal(frame.decode_telemetry(bytes(buttons))["photo_button"], True,
          "photo button")

    equal(frame.dialect_for_device_id(0x54), frame.Dialect.LEGACY,
          "0x54 is a legacy board")
    equal(frame.dialect_for_device_id(90), frame.Dialect.GL, "90 is a GL board")
    equal(frame.dialect_for_device_id(103), frame.Dialect.GL, "103 is a GL board")
    equal(frame.dialect_for_device_id(102), frame.Dialect.LEGACY,
          "102 is outside the GL range")


def test_command_gate(vectors):
    for case in vectors["command_gate"]:
        gate = frame.CommandGate()
        fired = [gate.feed(flags) for flags in case["flags"]]
        equal(fired, case["fires"], f"command gate: {case['name']}")

    # Emergency stop and take-off must never travel in the same byte, but a
    # gate still has to cope if they do.
    gate = frame.CommandGate()
    equal(gate.feed(0x05), 0x05, "two new bits both fire")
    equal(gate.feed(0x05), 0x00, "and neither fires again")


def test_timing_constants(vectors):
    timing = vectors["timing"]
    equal(timing["control_period_ms"], frame.CONTROL_PERIOD_MS, "control period")
    equal(timing["command_release_frames"], frame.COMMAND_RELEASE_FRAMES,
          "release frames")
    check(timing["failsafe_neutral_ms"] < timing["failsafe_cut_ms"],
          "the aircraft descends before it cuts the motors")
    check(timing["command_release_frames"] * timing["control_period_ms"]
          < timing["command_repeats"] * timing["control_period_ms"],
          "a repeat burst outlasts the release window, so repeats never "
          "re-fire")


def main():
    vectors = load()
    equal(vectors["protocol_version"], "1.0", "protocol version")

    test_axis_encoding(vectors)
    test_legacy_frames(vectors)
    test_rejected_frames(vectors)
    test_donor_dialects(vectors)
    test_checksums()
    test_telemetry()
    test_command_gate(vectors)
    test_timing_constants(vectors)

    if _failures:
        print(f"FAILED — {len(_failures)} of {_checks} checks")
        for failure in _failures:
            print(f"  {failure}")
        return 1
    print(f"ok — {_checks} checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
