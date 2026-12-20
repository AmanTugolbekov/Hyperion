"""Writes vectors.json from frame.py.

Run after changing frame.py, and commit the result. Implementations in other
languages read the JSON rather than reimplementing the generator, which is the
point: there is one definition of a correct frame in this project.

    python3 reference/generate_vectors.py
"""

import json
import os

import frame

HEADER = {
    "protocol_version": "1.0",
    "generated_by": "reference/generate_vectors.py",
    "note": (
        "Test vectors for the Hyperion control frame. Byte strings are "
        "lowercase hex without separators. See docs/PROTOCOL.md."
    ),
}


def _axis_cases():
    return [
        ("neutral sticks", 0.0, 0.0, 0.5, 0.0),
        ("full right roll", 1.0, 0.0, 0.5, 0.0),
        ("full left roll", -1.0, 0.0, 0.5, 0.0),
        ("full forward pitch", 0.0, 1.0, 0.5, 0.0),
        ("throttle at idle", 0.0, 0.0, 0.0, 0.0),
        ("throttle at climb", 0.0, 0.0, 1.0, 0.0),
        ("yaw clockwise", 0.0, 0.0, 0.5, 1.0),
    ]


def build():
    data = dict(HEADER)

    data["timing"] = {
        "control_period_ms": frame.CONTROL_PERIOD_MS,
        "failsafe_neutral_ms": frame.FAILSAFE_NEUTRAL_MS,
        "failsafe_cut_ms": frame.FAILSAFE_CUT_MS,
        "command_repeats": frame.COMMAND_REPEATS,
        "command_repeats_emergency": frame.COMMAND_REPEATS_EMERGENCY,
        "command_repeats_gyro": frame.COMMAND_REPEATS_GYRO,
        "command_release_frames": frame.COMMAND_RELEASE_FRAMES,
    }

    data["flags"] = {
        "legacy": frame.LEGACY_FLAGS,
        "gl_flags1": frame.GL_FLAGS1,
        "gl_flags2": frame.GL_FLAGS2,
        "wifi8k": frame.WIFI_8K_FLAGS,
    }

    # Stick position -> wire value, so a client's own axis maths is checked
    # before any framing is involved.
    data["axis_encoding"] = [
        {"stick": stick, "wire": frame.encode_axis(stick)}
        for stick in (-1.0, -0.5, -0.004, 0.0, 0.004, 0.5, 1.0)
    ]
    data["throttle_encoding"] = [
        {"stick": stick, "wire": frame.encode_throttle(stick)}
        for stick in (0.0, 0.25, 0.5, 0.75, 1.0)
    ]

    legacy = []
    for name, roll, pitch, throttle, yaw in _axis_cases():
        legacy.append({
            "name": name,
            "roll": frame.encode_axis(roll),
            "pitch": frame.encode_axis(pitch),
            "throttle": frame.encode_throttle(throttle),
            "yaw": frame.encode_axis(yaw),
            "flags": 0,
            "frame": frame.encode_legacy(
                frame.encode_axis(roll),
                frame.encode_axis(pitch),
                frame.encode_throttle(throttle),
                frame.encode_axis(yaw),
                0,
            ).hex(),
        })

    for command, bit in sorted(frame.LEGACY_FLAGS.items(), key=lambda kv: kv[1]):
        legacy.append({
            "name": f"neutral sticks with {command}",
            "roll": 128, "pitch": 128, "throttle": 128, "yaw": 128,
            "flags": bit,
            "frame": frame.encode_legacy(128, 128, 128, 128, bit).hex(),
        })

    data["legacy_frames"] = legacy

    data["gl_frames"] = [{
        "name": "neutral sticks, altitude hold",
        "roll": 128, "pitch": 128, "throttle": 128, "yaw": 128,
        "flags1": 0, "flags2": frame.GL_FLAGS2["altitude_hold"],
        "frame": frame.encode_gl(128, 128, 128, 128).hex(),
    }, {
        "name": "take off, altitude hold",
        "roll": 128, "pitch": 128, "throttle": 128, "yaw": 128,
        "flags1": frame.GL_FLAGS1["take_off"],
        "flags2": frame.GL_FLAGS2["altitude_hold"],
        "frame": frame.encode_gl(
            128, 128, 128, 128, frame.GL_FLAGS1["take_off"]).hex(),
    }]

    data["wifi8k_frames"] = [{
        "name": "neutral sticks",
        "roll": 128, "pitch": 128, "throttle": 128, "yaw": 128, "flags": 0,
        "frame": frame.encode_wifi8k(128, 128, 128, 128).hex(),
    }, {
        "name": "arm motors — note the checksum ignores the flags byte",
        "roll": 128, "pitch": 128, "throttle": 128, "yaw": 128,
        "flags": frame.WIFI_8K_FLAGS["arm_motors"],
        "frame": frame.encode_wifi8k(
            128, 128, 128, 128, frame.WIFI_8K_FLAGS["arm_motors"]).hex(),
    }]

    # Frames firmware must discard. A client that "repairs" one of these is
    # worse than one that drops it.
    good = bytearray(frame.encode_legacy(128, 100, 200, 128, 0))
    data["rejected_legacy_frames"] = [
        {"name": "bad checksum", "frame": (good[:7] + bytes([good[7] ^ 0xFF]) + good[8:]).hex()},
        {"name": "bad start byte", "frame": (bytes([0x04]) + good[1:]).hex()},
        {"name": "bad end byte", "frame": (good[:8] + bytes([0x9A])).hex()},
        {"name": "too short", "frame": bytes(good[:8]).hex()},
        {"name": "too long", "frame": (bytes(good) + bytes([0x00])).hex()},
        # Hand-built: encode_legacy refuses to produce this one, which is
        # the point — a decoder still has to reject it off the wire.
        {"name": "zero axis byte", "frame": bytes(
            [0x03, 0x66, 0x00, 128, 128, 128, 0x00, 0x00 ^ 128 ^ 128 ^ 128,
             0x99]).hex()},
    ]

    # Command gating: a flag stream in, the frames on which a command fires out.
    take_off = frame.LEGACY_FLAGS["take_off"]
    data["command_gate"] = [{
        "name": "ten repeats of one press fire once",
        "flags": [take_off] * 10,
        "fires": [take_off] + [0] * 9,
    }, {
        "name": "two presses with a long gap fire twice",
        "flags": [take_off] * 10 + [0] * 5 + [take_off] * 10,
        "fires": [take_off] + [0] * 14 + [take_off] + [0] * 9,
    }, {
        "name": "a gap shorter than the release window is still one press",
        "flags": [take_off] * 3 + [0, 0] + [take_off] * 3,
        "fires": [take_off] + [0] * 7,
    }]

    return data


if __name__ == "__main__":
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vectors.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(build(), handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(f"wrote {path}")
