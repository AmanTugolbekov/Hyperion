# Radio protocol

**Version 1.0.** This is the contract between the ground station and the
aircraft. The controller app implements the client side; firmware must
implement the server side for the app to fly it unchanged.

This document is the single source of truth for the wire format. No other
repository restates it — they link here. Every constant in it is also
available in machine-readable form, with test vectors, under
[`reference/`](../reference/): if prose and code disagree, the test vectors
decide.

Everything below was verified against real hardware — a commercial E88
quadcopter — unless a line says **[unverified]** or **[defined here]**.
**[defined here]** marks a rule this project chose for its own firmware
because no donor board provides one worth copying; those are requirements,
not observations.

See [CHANGELOG](#11-changelog) for what changed between versions.

---

## 1. Link

The aircraft is a Wi-Fi access point. The phone joins it and is handed an
address by DHCP; the aircraft is the gateway.

| | |
|---|---|
| Aircraft address | `192.168.1.1` (read the gateway rather than assuming) |
| Control | UDP, port **7099** |
| Camera | RTSP, TCP port **7070**, path `/webcam` |
| Stills on board | HTTP `http://192.168.1.1/PHOTO/O/`, thumbnails `/PHOTO/T/` |
| File access | FTP, user `ftp`, password `ftp` |

Two behaviours matter for anyone writing a client:

**The aircraft never answers ICMP.** It does reply to ARP, so a ping timing out
says nothing about whether it is alive.

**Closed ports are silently dropped, not refused.** No RST comes back, so a TCP
connect attempt hangs until it times out. A port scanner that treats a timeout
as "closed" will report every port closed, including the ones that work. Ask
`/proc/net/tcp` what the official app actually connects to instead.

## 2. Control channel

A control frame is sent every **40 ms (25 Hz)**, continuously, whether or not
the pilot is touching anything. The aircraft stops responding if the stream
stops — it is a dead-man switch, not a command queue. The exact timings a
Hyperion aircraft must honour are in [section 6](#6-failsafe-and-command-timing).

### 2.1 Legacy frame, 9 bytes

This is the frame the Hyperion firmware must implement. The other two dialects
in [section 4](#4-board-variants) exist only because donor hardware varies.

```
offset   0     1     2      3       4      5      6     7     8
       0x03  0x66  roll  pitch  throttle  yaw  flags   CS   0x99
```

| Offset | Field | Range | Neutral |
|---|---|---|---|
| 0 | start byte `0x03` | — | — |
| 1 | start byte `0x66` | — | — |
| 2 | roll | 1–255 | 128 |
| 3 | pitch | 1–255 | 128 |
| 4 | throttle | 1–255 | 128 — the aircraft holds altitude |
| 5 | yaw | 1–255 | 128 |
| 6 | flags | bit field, [section 3](#3-command-flags) | 0 |
| 7 | checksum | XOR of offsets 2–6 | — |
| 8 | end byte `0x99` | — | — |

`CS` is the XOR of bytes 2 through 6 — roll, pitch, throttle, yaw and flags.
The start and end bytes are **not** covered by it.

### 2.2 Axis directions

The official app's own stick wiring fixes these; a firmware that mirrors any of
them will fly backwards from the pilot's hand.

| Axis | 1 (minimum) | 128 | 255 (maximum) |
|---|---|---|---|
| roll | left | level | right |
| pitch | backward | level | forward |
| yaw | counter-clockwise | held | clockwise, seen from above |
| throttle | descend / idle | hold altitude | climb |

**Why the range starts at 1.** The official app clamps every axis to 1–255 and
never transmits 0. The reason is not documented anywhere and was not recovered
from the application. Firmware should therefore treat an axis byte of 0 as a
malformed frame rather than as "minimum", and discard the frame — the same way
it treats a bad checksum. **[defined here]**

**Throttle is always sent as a one-sided value**, 1–255 with 128 as hover, even
on aircraft that hold altitude. A client that models its throttle stick as
−1…+1 must map it to 0…1 before encoding. This is the one place where the
stick's feel and the wire format deliberately differ: the stick springs back to
centre, and centre encodes as 128.

## 3. Command flags

**The flags byte is dialect-specific.** The same bit means different things on
different boards — on GL boards `0x02` cuts the motors, while on Legacy boards
it lands gently. A client that uses one table for all three dialects will,
sooner or later, send an emergency stop when the pilot asked for a landing.
Each dialect's table is below; [section 4](#4-board-variants) says how to tell
which board you are talking to.

### 3.1 Legacy — offset 6

| Bit | Command |
|---|---|
| `0x01` | Take off |
| `0x02` | Land |
| `0x04` | Emergency stop — cuts the motors immediately |
| `0x08` | 360° flip |
| `0x10` | Headless mode |
| `0x20` | Return to home |
| `0x40` | Unassigned on this dialect. WIFI_8K uses it to arm the motors; whether a Legacy board acts on it was never tested. **[unverified]** |
| `0x80` | Gyro calibration |

### 3.2 GL — two flag bytes, offsets 7 and 8

| flags1 bit (offset 7) | Command |
|---|---|
| `0x01` | Take off **and** land — one bit toggles both on these boards |
| `0x02` | Emergency stop |
| `0x04` | Gyro calibration |
| `0x08` | 360° flip |

| flags2 bit (offset 8) | Command |
|---|---|
| `0x01` | Headless mode |
| `0x02` | Altitude hold — these boards expect it set on every frame |

### 3.3 WIFI_8K — offset 5

| Bit | Command |
|---|---|
| `0x01` | Take off |
| `0x02` | Land |
| `0x04` | Emergency stop |
| `0x08` | 360° flip |
| `0x10` | Headless mode |
| `0x40` | Arm motors — required before take-off will lift on this board |
| `0x80` | Gyro calibration |

### 3.4 Bits left for Hyperion

On the Legacy dialect every bit but `0x40` is spoken for, and `0x40` already
carries a meaning on a sibling board. **There is no room in the flags byte for
the gripper.** Section 9 says what to do instead; "extend the flags byte",
which earlier versions of this document suggested, does not fit.

## 4. Board variants

Hardware sold under one model name is not one design. Three dialects are known;
the client detects which it is talking to rather than assuming.

| Variant | Port | Frame | Identified by |
|---|---|---|---|
| **Legacy** | UDP 7099 | 9 bytes, [2.1](#21-legacy-frame-9-bytes) | Replies with a status packet |
| **GL** | UDP 7099 | 21 bytes, [4.1](#41-gl-frame-21-bytes) | Device id in telemetry byte 0: 82, 85, 88, 103, or 90–101 |
| **WIFI_8K** | UDP 8090 | 8 bytes, [4.2](#42-wifi_8k-frame-8-bytes) | Never replies; needs the mode switch below |

Detection goes "try 7099 first": send the `01 01` heartbeat and wait. A reply
proves a 7099 board and its first byte names the dialect. Silence proves
nothing, because WIFI_8K boards are silent even when healthy — so the client
falls through to the mode switch and lets the pilot judge from the sticks.

### 4.1 GL frame, 21 bytes

```
offset   0     1     2     3      4       5      6      7      8    9…18   19    20
       0x03  0x66  0x14  roll  pitch  throttle  yaw  flags1 flags2  zero   CS   0x99
```

`0x14` is 20 — the number of bytes that follow the `0x03` start byte, i.e. a
length marker. Offsets 9–18 are sent as zero and their purpose is unknown.
`CS` at offset 19 is the XOR of roll, pitch, throttle, yaw, flags1 and flags2.

### 4.2 WIFI_8K frame, 8 bytes

```
offset   0     1      2       3      4     5     6     7
       0x66  roll  pitch  throttle  yaw  flags  CS   0x99
```

No `0x03` start byte, and **the checksum excludes the flags byte**: `CS` is the
XOR of roll, pitch, throttle and yaw only. This is the single most common way
to get a WIFI_8K board to ignore a client that is otherwise correct.

**WIFI_8K boards boot bound to their physical remote** and discard Wi-Fi
commands until told otherwise. Send `42 76` to UDP **8080** to take control, and
`42 77` to release it. Without this the aircraft looks like it is ignoring the
pilot entirely.

**Open question — the idle keepalive. [unverified]** The controller app keeps a
silent WIFI_8K board awake by sending `AA 80 80 00 80 00 80 55` to UDP 8090
roughly every 790 ms. The field positions match a control frame with throttle
at zero, but the envelope does not: control frames start `0x66` and end `0x99`,
while this one starts `0xAA` and ends `0x55`. One of the two envelopes must be
wrong, and because these boards never answer, neither can be confirmed from
traffic alone. Nobody has had a WIFI_8K board in hand since this was noticed.
Until one is tested, treat the keepalive as unproven and do not copy it into a
new client.

### 4.3 Which dialect Hyperion speaks

The reference aircraft advertises the Wi-Fi network **`WIFI-UFO-8c4225`**.
Note that the name says "UFO" and nothing about E88 — a client matching network
names must not read "UFO" as the generic dialect, or it will drive this board
with the wrong frame format and the aircraft will ignore it entirely.

The reference aircraft reports device id **0x54 (84)**, which is not in the GL
list, so it runs the Legacy dialect on UDP 7099. Its replies are described in
[section 8](#8-what-the-aircraft-reports-back).

Hyperion firmware implements **the Legacy frame only**. It is the simplest, it
answers, and the controller app treats it as the default. The GL and WIFI_8K
dialects are documented so the existing app keeps working with donor hardware;
no Hyperion aircraft will ever speak them.

## 5. Camera

RTSP at `rtsp://192.168.1.1:7070/webcam`, MJPEG carried over RTP. The RTSP
session runs over TCP 7070; media arrives on a pair of UDP ports the client
chooses during SETUP.

The stream reports **240×320 — portrait** — because the camera is mounted
sideways. Clients should rotate based on the reported dimensions rather than
hard-coding an angle, so that a correctly mounted camera is not rotated wrongly.

Resolution is the camera's real output, not a client-side limit.

**Recording needs a client-side muxer.** The libmpv build shipped by media_kit
for Android carries no muxers at all — asking it to record answers
`recorder: Output format not found` and disables itself, whatever the file
extension. A client that wants clips has to assemble them itself; pulling a
JPEG frame from the player on a timer and writing MJPEG/AVI works, and costs
no re-encoding because the frames are already JPEG.

## 6. Failsafe and command timing

Everything in this section is **[defined here]**. The donor board's own
timings were never measured, and a client cannot discover them; these are the
numbers a Hyperion aircraft must honour, and the numbers a client may rely on.

| Constant | Value | Meaning |
|---|---|---|
| `CONTROL_PERIOD_MS` | 40 | One control frame every 40 ms, 25 Hz |
| `FAILSAFE_NEUTRAL_MS` | 500 | No valid frame for this long → ignore the last sticks, hold level, begin a slow descent |
| `FAILSAFE_CUT_MS` | 3000 | Still nothing → cut the motors |
| `COMMAND_REPEATS` | 10 | Frames a command rides on, by default |
| `COMMAND_RELEASE_FRAMES` | 3 | Frames a bit must be clear before it counts as a new command |

### 6.1 Why two failsafe stages

Cutting the motors the instant a packet is late turns a half-second radio
glitch into a crash; never cutting them turns a dropped link into a fly-away.
So: at 500 ms the aircraft stops trusting the stale sticks and starts coming
down under its own control, and at 3 s, if the pilot has not come back, it
stops. The pilot's own emergency stop is unaffected by both — it is immediate.

A frame is "valid" if its length, start bytes, end byte and checksum all match
and no axis byte is 0. An invalid frame does not refresh the failsafe timer.

### 6.2 Repeated commands, and telling two presses apart

A single command packet is routinely lost. Commands are therefore carried on
**ten consecutive control frames** rather than sent once — 25 for emergency
stop, 20 for gyro calibration, since those matter most.

The receiving side must treat a repeated flag as one command, not ten. Edge
detection alone is not enough, because it cannot tell ten repeats of one
take-off from the pilot pressing take-off twice. The rule is:

> A set bit counts as a **new** command only if that bit was clear in the
> previous `COMMAND_RELEASE_FRAMES` (3) frames.

At 25 Hz that is 120 ms of release, well inside the 400 ms a ten-frame repeat
occupies, so a genuine second press is always distinguishable from a repeat.

### 6.3 One command at a time

A client must not merge two commands into one flags byte. Take-off (`0x01`) and
land (`0x02`) OR'd together are `0x03`, which is in no table in
[section 3](#3-command-flags) and which firmware cannot interpret. Commands
queue; they do not combine. Emergency stop is the one exception: it pre-empts
whatever is queued rather than waiting behind it.

## 7. Platform traps

Two problems that look like protocol faults but are not.

**Android routes the traffic away.** The aircraft's access point offers no
internet, so Android marks the network unusable and sends every packet over
mobile data instead. Nothing reaches the drone, and nothing reports an error.
The client must pin its sockets with `ConnectivityManager.bindProcessToNetwork`.
The network request must *not* ask for `NET_CAPABILITY_INTERNET`, or it will
never match.

**The throttle stick means different things on different aircraft.** Where the
aircraft holds its own altitude, centre is hover and the stick should spring
back. Where throttle is raw motor power, the stick must stay where it is left
and start at the bottom — otherwise a centred stick means half power the moment
the motors arm. Either way the wire value is 1–255 with 128 as centre; see
[2.2](#22-axis-directions).

## 8. What the aircraft reports back

The Legacy board does answer, contrary to what a naive probe suggests. Over one
session it sent 422 replies, **every one of them identical**:

```
54 00 00 00 00        5 bytes
```

Byte 0 is the device id (0x54). Bytes 1–4 were zero throughout, with the
battery around half charge — so none of them carries a charge level.

**This board therefore has no telemetry.** The official app's parser reads its
battery and altitude from a longer packet and only enters that branch when the
reply is at least 15 bytes long. A 5-byte reply never reaches it. The stock app
cannot show a charge level on this hardware either; the data is not sent.

### 8.1 The long reply, on boards that send one

| Offset | Field |
|---|---|
| 0 | Device id |
| 2 | `0x4D` — the physical remote's photo button was pressed; acknowledge with `09 01` |
| 2 | `0x58` — its video button was pressed; acknowledge with `09 02` |
| 5 | Battery percent |
| 8 | Height, in decimetres |

Only packets of **15 bytes or more** carry offsets 5 and 8. Shorter replies
have neither, and a client must not read those offsets out of a short packet —
it will report a fabricated charge level from whatever happens to be there.

### 8.2 What a client must not invent

Treat a short reply as a liveness signal and nothing more. A client should show
no battery indicator rather than a fabricated one — and the same goes for
signal strength, which no dialect reports at all. "100%" shown permanently is
worse than nothing, because it hides the one thing the reply does prove and the
one thing it does not.

What the reply *does* prove is that the aircraft is alive. A client should
therefore watch for the replies stopping: no reply for `FAILSAFE_NEUTRAL_MS`
means the link is gone, and the pilot needs to be told so on the screen, not
left looking at a stale, confident-looking HUD. On a dialect that never replies
there is nothing to watch, and the client should say that too rather than
implying a healthy link.

**For Hyperion's own firmware the short reply is a gap worth closing.** Sending
real battery and altitude in a packet of 15 bytes or more costs nothing, uses
the layout in 8.1 that the app already understands, and makes the aircraft
safer to fly — a pilot who cannot see the charge finds out it was low by
watching the aircraft drop.

## 9. How this was determined

Published reverse-engineering notes for this drone family contradict each other
on both the control port and the video transport, and their authors state they
never confirmed against hardware. Two implementations built from those notes did
not work.

What settled it was reading the manufacturer's own application:

```bash
adb shell pm path com.cooingdv.rcufo
adb pull <base.apk>
apkanalyzer dex code --class com.cooingdv.rcufo.socket.Config base.apk
```

The constants were in plain sight:

```
SERVER_IP             = "192.168.1.1"
PREVIEW_ADDRESS       = "rtsp://192.168.1.1:7070/webcam"
SEND_COMMAND_INTERVAL = 40
UdpComm.getInstance("192.168.1.1", 7099)
```

Then cross-checked against reality: while the official app was connected,
`/proc/net/tcp` showed an established session to `192.168.1.1:7070` and video
arriving over RTP on a pair of UDP ports.

**The lesson worth keeping:** when a device's protocol is undocumented, read the
software that already speaks it before trusting second-hand descriptions.

## 10. Still to design

- **Gripper commands.** Hyperion-specific, and they do **not** fit in the flags
  byte — see [3.4](#34-bits-left-for-hyperion). The two candidates are a second
  command byte appended to the Legacy frame (which changes the frame length and
  so needs a new start byte or a length marker, as the GL dialect uses), or a
  separate command on its own UDP port, which keeps the flight frame untouched
  at the cost of a second dead-man switch to reason about. The first is
  preferred: one channel, one failsafe.
- **Grip feedback.** Whether something is actually held belongs in the long
  reply of [8.1](#81-the-long-reply-on-boards-that-send-one), at an offset
  past 8.

## 11. Changelog

### 1.0

First numbered version. Against the unnumbered document that preceded it:

- The Legacy frame's offset row was wrong — it labelled nine fields with eight
  numbers, so every offset from `throttle` on was unlabelled or off by one.
  Offsets are now given as a table as well as a diagram.
- The flags table was presented as universal. It is Legacy-only; GL and
  WIFI_8K have their own, now in [section 3](#3-command-flags), and they
  disagree about which bit cuts the motors.
- `0x40` was missing from the flags table entirely, while the controller app
  was already sending it to arm WIFI_8K boards.
- The GL and WIFI_8K frame layouts were described only by length. Both are now
  written out byte by byte.
- Axis directions and the meaning of the 1–255 range were not stated at all.
- Failsafe timings, the repeat-release rule and the ban on merging commands
  were not specified; firmware had no numbers to implement. Now
  [section 6](#6-failsafe-and-command-timing).
- The long telemetry reply was mentioned in passing ("offsets 5 and 8") but
  never laid out. Now [8.1](#81-the-long-reply-on-boards-that-send-one).
- The gripper was to "extend the flags byte". There is no room; corrected in
  [3.4](#34-bits-left-for-hyperion) and [section 10](#10-still-to-design).
- The WIFI_8K keepalive's conflicting envelope is now recorded as an open
  question instead of being absent.
