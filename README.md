# Hyperion

A smart drone that picks up, carries and releases lightweight objects, so that
small items can be moved without a person present.

Built at **Ala-Too International University**.

---

## The idea

Most consumer drones observe. Hyperion is meant to *act*: a gripping mechanism
lets the aircraft collect a small object, fly it somewhere, and put it down
again. The target uses are the ordinary ones that are tedious or awkward for a
person — delivering a small package across a site, retrieving something from a
roof or a ravine, moving parts between benches in a workshop.

The project is deliberately split into three working parts, each with its own
repository, so that the mobile app, the flight software and the physical
airframe can be developed and reviewed independently.

## Repositories

| Repository | Contents | Status |
|---|---|---|
| [Hyperion_drone_controller_app](https://github.com/AmanTugolbekov/Hyperion_drone_controller_app) | Flutter ground station: FPV video, sticks, telemetry | **Flying** — control and camera verified on hardware |
| [Hyperion_drone_firmware](https://github.com/AmanTugolbekov/Hyperion_drone_firmware) | Flight controller and gripper firmware | Planned — not started |
| [Hyperion_drone_hardware](https://github.com/AmanTugolbekov/Hyperion_drone_hardware) | Airframe, gripper, electronics, BOM | In progress — E88 airframe measured and modelled |
| [Hyperion_drone_simulator](https://github.com/AmanTugolbekov/Hyperion_drone_simulator) | Browser flight trainer, flown with Arduino joysticks | Working — trainer flies, controller verified on hardware |
| **Hyperion** (this one) | System overview, protocol specification, reference codec | — |

## How the parts fit together

```
┌──────────────────┐   Wi-Fi    ┌──────────────────┐
│  Ground station  │ ---------> │   Drone          │
│  (Android phone) │   UDP      │                  │
│                  │            │  flight control  │
│  sticks ─────────┼──commands─>│  gripper         │
│  video  <────────┼──RTSP──────┤  camera          │
│  telemetry <─────┼──UDP───────┤  sensors         │
└────────┬─────────┘            └─────────┬────────┘
         │                                │
         └──────── docs/PROTOCOL.md ──────┘
                   reference/vectors.json
                   both sides test against it

┌──────────────────┐
│    Simulator     │  same stick layout and feel, no aircraft at risk
│    (browser)     │  trains the pilot, never the software
└──────────────────┘
```

The phone and the aircraft share no code. They agree only on a wire protocol,
which is written down in [docs/PROTOCOL.md](docs/PROTOCOL.md). That document is
the contract between the controller repository and the firmware repository: if
the firmware honours it, the existing app flies the aircraft unchanged.

### The contract is testable, not just written down

Prose makes a poor contract — two people can read "XOR of bytes 2 through 6"
and write two different checksums, and neither finds out until an aircraft
ignores a pilot. So the protocol ships with an executable copy of itself in
[`reference/`](reference/): an encoder, a decoder, and `vectors.json`, a set of
test vectors generated from them.

```bash
python3 reference/test_frame.py
```

The ground station keeps a copy of those vectors and asserts its own encoder
reproduces every frame in them. The firmware will have to pass the same ones.
Two implementations that both pass agree with each other by construction,
without either having read the other's code.

The protocol is versioned (**1.0**), and `docs/PROTOCOL.md` carries a changelog.
A breaking change means a version bump and regenerated vectors, which the
dependent repositories then have to adopt deliberately — rather than finding
out in the air.

## Current state

The ground station exists and works. It is being developed against a commercial
E88 quadcopter, which stands in for the Hyperion airframe while that airframe is
being built. This is deliberate: it keeps the app honest about real radio
conditions — dropped packets, a silent aircraft, a camera that streams sideways
— instead of against a simulator that always behaves.

There is a simulator in the project, but it trains the pilot rather than the
software: a browser quadcopter flown with two analogue sticks on an Arduino, so
a beginner can learn the stick layout, hovering and landing without risking the
aircraft. The ground station is never tested against it — see
[the simulator repository](https://github.com/AmanTugolbekov/Hyperion_drone_simulator),
or fly it in a browser at
<https://amantugolbekov.github.io/Hyperion_drone_simulator/>.

The two do, however, have to agree about what a stick position means, and for
a while they did not: the trainer softened the sticks and the ground station
did not, so a pilot trained on gentler controls than the aircraft has. The
simulator now carries an "As the aircraft" preset, and proves the match against
the same test vectors as the app.

The protocol that commercial drone speaks was recovered by reading its own
application, not guessed, and verified against live traffic. The write-up is in
[docs/PROTOCOL.md](docs/PROTOCOL.md); it doubles as a worked example of how to
approach an undocumented aircraft.

The airframe work now targets the same E88. Its replacement frame is designed
and prints, with every dimension measured on the aircraft rather than estimated
— see [the hardware repository](https://github.com/AmanTugolbekov/Hyperion_drone_hardware).
That makes the E88 less of a stand-in and more of the first Hyperion airframe:
the gripper, when it exists, mounts to a frame we control.

## What is still ahead

- Flight controller firmware, and the gripper servo control alongside it
- **Deciding how the gripper is commanded at all.** The protocol used to say
  "extend the flags byte"; it turns out there is no room — every bit of the
  Legacy flags byte is taken, and the one that looks free already means
  something on a sibling board. The two real options are written up in §10 of
  the protocol, and the choice blocks the gripper firmware
- Mechanical design of the gripper and its mounting
- Printing and flying the E88 airframe — it is modelled and checked, but no
  part of it has been printed yet
- Telemetry *from the aircraft*. The ground station already reads battery and
  altitude out of a long reply and shows them; the reference board simply
  never sends one. Hyperion's firmware should, in the layout of §8.1, and the
  indicator appears with no change to the app
- Autonomy: object detection and assisted positioning over a target
- Feeding real telemetry into the simulator, so training matches the aircraft

## License

Coursework at Ala-Too International University. Ask before reuse.
