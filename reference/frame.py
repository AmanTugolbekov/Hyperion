"""Reference encoder and decoder for the Hyperion control frame.

This is the executable half of docs/PROTOCOL.md. Where the prose and this file
disagree, the test vectors in vectors.json decide — they are generated from
here and consumed by every implementation in the project, so a client and a
firmware that both pass them agree with each other by construction.

Dependency-free and deliberately dull: no classes where a function will do, no
I/O, no third-party imports. It is a specification, not a library.
"""

import math
from enum import Enum

# --- Timing, from docs/PROTOCOL.md section 6 -------------------------------

CONTROL_PERIOD_MS = 40
"""One control frame every 40 ms (25 Hz), whether or not the sticks moved."""

FAILSAFE_NEUTRAL_MS = 500
"""No valid frame for this long: drop the stale sticks and descend."""

FAILSAFE_CUT_MS = 3000
"""Still nothing: cut the motors."""

COMMAND_REPEATS = 10
"""Frames one command rides on, because single packets are lost routinely."""

COMMAND_REPEATS_EMERGENCY = 25
COMMAND_REPEATS_GYRO = 20

COMMAND_RELEASE_FRAMES = 3
"""Frames a bit must be clear before a set bit counts as a new command."""

# --- Axes ------------------------------------------------------------------

AXIS_MIN = 1
AXIS_NEUTRAL = 128
AXIS_MAX = 255


def _round_half_away_from_zero(value):
    """Rounds .5 away from zero, the way Dart's num.round() does.

    Python's built-in round() breaks ties to the nearest even number, so
    round(64.5) is 64 where Dart's (64.5).round() is 65. That one-count
    difference is invisible in a drone's flight and completely visible in a
    frame comparison, and it is exactly what these vectors exist to catch: the
    first run of the ground station against them disagreed on two stick
    positions out of twelve, both of them exact halves.

    The ground station's rounding is the one that has flown, so it is the one
    specified here.
    """
    if value < 0:
        return -int(math.floor(-value + 0.5))
    return int(math.floor(value + 0.5))


def encode_axis(value, trim=0.0):
    """Maps a -1..1 stick position to the 1..255 wire value.

    0 is never transmitted: see docs/PROTOCOL.md section 2.2.
    """
    scaled = max(-1.0, min(1.0, value + trim)) * 127 + AXIS_NEUTRAL
    return max(AXIS_MIN, min(AXIS_MAX, _round_half_away_from_zero(scaled)))


def encode_throttle(value):
    """Maps a 0..1 throttle position to the 1..255 wire value.

    Throttle is one-sided on the wire even where the stick springs back to
    centre; 0.5 encodes as 128, which means "hold altitude".
    """
    clamped = max(0.0, min(1.0, value))
    return max(AXIS_MIN,
               min(AXIS_MAX, _round_half_away_from_zero(clamped * 254) + 1))


# --- Dialects --------------------------------------------------------------

class Dialect(Enum):
    LEGACY = "legacy"
    GL = "gl"
    WIFI_8K = "wifi8k"


# Flags, per dialect. The same bit does not mean the same thing across
# dialects; see docs/PROTOCOL.md section 3.

LEGACY_FLAGS = {
    "take_off": 0x01,
    "land": 0x02,
    "emergency_stop": 0x04,
    "flip": 0x08,
    "headless": 0x10,
    "return_home": 0x20,
    "gyro_calibration": 0x80,
}

GL_FLAGS1 = {
    "take_off": 0x01,
    "land": 0x01,  # one bit toggles both on these boards
    "emergency_stop": 0x02,
    "gyro_calibration": 0x04,
    "flip": 0x08,
}

GL_FLAGS2 = {
    "headless": 0x01,
    "altitude_hold": 0x02,  # expected on every frame
}

WIFI_8K_FLAGS = {
    "take_off": 0x01,
    "land": 0x02,
    "emergency_stop": 0x04,
    "flip": 0x08,
    "headless": 0x10,
    "arm_motors": 0x40,
    "gyro_calibration": 0x80,
}

LEGACY_LENGTH = 9
GL_LENGTH = 21
WIFI_8K_LENGTH = 8


class FrameError(ValueError):
    """A frame that firmware must discard rather than act on."""


# --- Legacy, the dialect Hyperion speaks -----------------------------------

def encode_legacy(roll, pitch, throttle, yaw, flags=0):
    """Builds the 9-byte Legacy frame of docs/PROTOCOL.md section 2.1."""
    _check_axes(roll, pitch, throttle, yaw)
    _check_flags(flags)
    body = [roll, pitch, throttle, yaw, flags]
    return bytes([0x03, 0x66] + body + [_xor(body), 0x99])


def decode_legacy(frame):
    """Validates a Legacy frame and returns its fields.

    Raises FrameError on anything firmware must not act on: wrong length,
    wrong envelope, bad checksum, or an axis byte of 0.
    """
    if len(frame) != LEGACY_LENGTH:
        raise FrameError(f"expected {LEGACY_LENGTH} bytes, got {len(frame)}")
    if frame[0] != 0x03 or frame[1] != 0x66:
        raise FrameError("bad start bytes")
    if frame[8] != 0x99:
        raise FrameError("bad end byte")
    body = list(frame[2:7])
    if frame[7] != _xor(body):
        raise FrameError("bad checksum")
    roll, pitch, throttle, yaw, flags = body
    if 0 in (roll, pitch, throttle, yaw):
        raise FrameError("axis byte 0 is never transmitted")
    return {
        "roll": roll,
        "pitch": pitch,
        "throttle": throttle,
        "yaw": yaw,
        "flags": flags,
    }


# --- Donor dialects, for the ground station only ---------------------------

def encode_gl(roll, pitch, throttle, yaw, flags1=0, flags2=GL_FLAGS2["altitude_hold"]):
    """Builds the 21-byte GL frame of docs/PROTOCOL.md section 4.1."""
    _check_axes(roll, pitch, throttle, yaw)
    _check_flags(flags1)
    _check_flags(flags2)
    frame = bytearray(GL_LENGTH)
    frame[0] = 0x03
    frame[1] = 0x66
    frame[2] = 0x14  # 20 bytes follow the start byte
    frame[3] = roll
    frame[4] = pitch
    frame[5] = throttle
    frame[6] = yaw
    frame[7] = flags1
    frame[8] = flags2
    frame[19] = _xor([roll, pitch, throttle, yaw, flags1, flags2])
    frame[20] = 0x99
    return bytes(frame)


def encode_wifi8k(roll, pitch, throttle, yaw, flags=0):
    """Builds the 8-byte WIFI_8K frame of docs/PROTOCOL.md section 4.2.

    Note the narrower checksum: it covers the axes only, never the flags.
    """
    _check_axes(roll, pitch, throttle, yaw)
    _check_flags(flags)
    return bytes([
        0x66, roll, pitch, throttle, yaw, flags,
        _xor([roll, pitch, throttle, yaw]),
        0x99,
    ])


# --- Telemetry -------------------------------------------------------------

TELEMETRY_LONG_MIN = 15
"""Below this length a reply carries no battery and no height."""


def decode_telemetry(packet):
    """Reads what a reply actually contains, and nothing more.

    Short replies prove only that the aircraft is alive. Battery and height
    are returned as None for them rather than read out of bytes that do not
    hold them; see docs/PROTOCOL.md section 8.
    """
    if not packet:
        raise FrameError("empty packet")
    result = {
        "device_id": packet[0],
        "battery_percent": None,
        "height_metres": None,
        "photo_button": len(packet) > 2 and packet[2] == 0x4D,
        "video_button": len(packet) > 2 and packet[2] == 0x58,
    }
    if len(packet) >= TELEMETRY_LONG_MIN:
        result["battery_percent"] = packet[5]
        result["height_metres"] = packet[8] / 10.0  # decimetres on the wire
    return result


GL_DEVICE_IDS = frozenset({82, 85, 88, 103} | set(range(90, 102)))


def dialect_for_device_id(device_id):
    """Which 7099 dialect a reply's first byte names."""
    return Dialect.GL if device_id in GL_DEVICE_IDS else Dialect.LEGACY


# --- Command gating, docs/PROTOCOL.md section 6.2 --------------------------

class CommandGate:
    """Turns a stream of repeated flag bytes back into discrete commands.

    Firmware needs this to tell ten repeats of one take-off from the pilot
    pressing take-off twice: a set bit is a new command only once it has been
    clear for COMMAND_RELEASE_FRAMES frames.
    """

    def __init__(self, release_frames=COMMAND_RELEASE_FRAMES):
        self._release_frames = release_frames
        self._clear_for = {}

    def feed(self, flags):
        """Returns the bits that are new commands in this frame."""
        fired = 0
        for bit in (1 << n for n in range(8)):
            clear_for = self._clear_for.get(bit, self._release_frames)
            if flags & bit:
                if clear_for >= self._release_frames:
                    fired |= bit
                self._clear_for[bit] = 0
            else:
                self._clear_for[bit] = clear_for + 1
        return fired


# --- Shared helpers --------------------------------------------------------

def _xor(values):
    result = 0
    for value in values:
        result ^= value
    return result


def _check_axes(*values):
    for value in values:
        if not AXIS_MIN <= value <= AXIS_MAX:
            raise FrameError(f"axis {value} outside {AXIS_MIN}..{AXIS_MAX}")


def _check_flags(flags):
    if not 0 <= flags <= 0xFF:
        raise FrameError(f"flags {flags} outside 0..255")
