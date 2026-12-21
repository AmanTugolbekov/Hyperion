# -*- coding: utf-8 -*-
"""The report's text. Layout lives in docx_style.py.

Everything here is drawn from the project's repositories, the team's own
records and checks run on 20 December 2026. Where no measurement exists the
text says so rather than estimating.
"""

COVER = {
    'title': 'Hyperion',
    'subtitle': 'A Wi-Fi ground station and airframe for a small carrying drone',
    'team_name': 'D000 - Hyperion',
    'team_id': 'CSC_24_0000',
    'members': [
        'Tugolbekov Aman - Team leader',
        'Mashova Aiturgan',
        'Turdubekov Sardarbek',
        'Abdullaeva Asema',
        'Zamirov Mirrad',
        'Saatov Jumabek',
    ],
    'instructor': 'Nurbekov Mirlan',
    'class_group': 'CSC-24',
    'date': '25 December 2026',
    'semester': 'First semester, 3rd year, 2026-2027',
}

ABSTRACT = (
    "Consumer drones in the low-cost bracket observe their surroundings but "
    "cannot act on them, and the aircraft in that bracket ship with "
    "undocumented radio protocols, so a team that wants to extend one has "
    "nothing to build against. This project set out to produce an aircraft "
    "that picks up and moves a small object, and, as the groundwork for it, "
    "an open and verified control contract together with a ground station "
    "that flies a real aircraft. A commercial E88 Pro quadcopter was used as "
    "the donor. Its control protocol was recovered by reading the "
    "manufacturer's own application and confirmed against live traffic, then "
    "written up as a versioned specification with an executable reference "
    "codec and a shared set of test vectors. An Android ground station, a "
    "browser flight trainer and a measured replacement airframe were "
    "developed around that contract. The final version flew the donor "
    "aircraft over Wi-Fi with working take-off, landing, emergency stop and "
    "live first-person video, and a still captured through the application "
    "measured 320 x 240 pixels, matching the camera resolution recorded in "
    "the specification. Three independent implementations reproduced all 278 "
    "protocol test vectors without a mismatch. The gripper, which is the "
    "project's defining feature, was not built, and the replacement airframe "
    "was assembled but not flown, so the carrying capability remains "
    "unevaluated."
)

CH1_INTRO = [
    "Moving a small object a short distance is a routine task that still "
    "costs a person a walk: a spare part carried between benches in a "
    "workshop, a sample taken across a field, a tool passed up to a roof. "
    "The intended users of this project are the people who make those trips "
    "- workshop and laboratory staff on a campus, and, with a camera "
    "aboard, agricultural users inspecting ground that is awkward to reach "
    "on foot.",

    "Drones in the price bracket those users can afford are built to look, "
    "not to act. They carry a camera and a radio, and the manufacturer's "
    "application flies them; nothing in the package lets an owner add a "
    "mechanism or write software of their own. The difficulty this project "
    "addresses begins there: before anything can be added to such an "
    "aircraft, somebody has to establish how it is controlled, and that "
    "information is not published.",

    "Hyperion is a drone intended to collect a small object, carry it and "
    "put it down again, together with the ground station that flies it. The "
    "work is split across four repositories - an umbrella repository holding "
    "the system overview and the radio protocol, a ground station, an "
    "airframe repository and a firmware repository - so that the software, "
    "the aircraft and the specification can be developed and reviewed "
    "independently. The purpose of this report is to set out what that "
    "division produced, what was measured and what remains unproven.",
]

CH1_BACKGROUND = [
    "The aircraft used throughout the project is an E88 Pro, a widely sold "
    "Wi-Fi quadcopter. Aircraft of this family present themselves as a "
    "Wi-Fi access point; a phone joins the network and the manufacturer's "
    "application sends control frames to the aircraft over UDP while the "
    "aircraft returns a camera stream. None of this is documented by the "
    "manufacturer.",

    "Published work on this family of aircraft is concerned with their "
    "security rather than with building on them. Gordon et al. (2019) show "
    "that a consumer Wi-Fi drone can be taken over because its access point "
    "carries no password, and Schiller et al. (2023) reverse engineer a "
    "manufacturer\u2019s link and report sixteen vulnerabilities in it. Both "
    "establish that these protocols can be recovered; neither publishes an "
    "interface a third party could fly an aircraft with.",

    "Several reverse-engineering notes for this drone family are published "
    "online. They disagree with one another on both the control port and the "
    "transport used for video, and their authors state that they never "
    "confirmed their findings against hardware. Two implementations written "
    "from those notes during this project did not work, which is the direct "
    "evidence that second-hand descriptions were not a usable foundation.",

    "The relevant comparison is therefore not between competing products but "
    "between ways of obtaining the interface. Guessing from published notes "
    "failed. Reading the manufacturer's own application succeeded: the "
    "constants were recovered from it and then checked against live traffic, "
    "which is the approach this project adopted and documented.",

    "On the mechanical side, reviews of aerial manipulation (Saunders, "
    "Saeedi and Li, 2024; Meng et al., 2022) describe grippers for aircraft "
    "carrying their own flight stacks, and purpose-built mechanisms such as "
    "that of Hingston et al. (2020) assume a platform whose commands the "
    "designer controls. That assumption is exactly what the owner of a "
    "low-cost aircraft does not have.",

    "The gap the project addresses is the absence of an open, verified "
    "control contract for an aircraft in this class, and the absence of any "
    "carrying mechanism on aircraft at this price. Closing the first is what "
    "makes the second possible for a team without access to a commercial "
    "flight stack.",
]

CH2_PROBLEM = [
    "A team that wishes to extend a low-cost Wi-Fi quadcopter - by adding a "
    "mechanism, replacing the airframe or writing its own flight software - "
    "cannot do so because the aircraft's control interface is undocumented, "
    "and the descriptions available in public contradict each other and are "
    "unverified. Without that interface, no software written outside the "
    "manufacturer's application can fly the aircraft, and no added mechanism "
    "can be commanded.",

    "The part of this problem the project can address is the interface "
    "itself and what can be built on it within one semester: a documented "
    "and independently verified control contract, a ground station that "
    "flies a real aircraft through it, an airframe the team controls, and a "
    "carrying mechanism mounted to that airframe.",
]

OBJECTIVES = [
    ('O-01',
     'An open control contract for the donor aircraft that an independent '
     'implementation can fly it with',
     'Two or more independent implementations reproduce every published test '
     'vector with no mismatch',
     'T-05'),
    ('O-02',
     'A ground station that flies the aircraft over Wi-Fi',
     'Stick input, take-off, landing and emergency stop each produce their '
     'documented action on the aircraft in flight',
     'T-01, T-02'),
    ('O-03',
     'Live first-person video and still capture on the pilot\u2019s phone',
     'A continuous image during flight, and a saved still whose resolution '
     'matches the camera resolution in the specification',
     'T-03, T-04'),
    ('O-04',
     'A flight trainer whose controls respond as the real aircraft does',
     'Trainer stick output encodes to the same protocol values as the ground '
     'station produces',
     'T-06'),
    ('O-05',
     'An airframe under the team\u2019s own control carrying the donor '
     'electronics',
     'The airframe is assembled and flown under the ground station',
     'T-08'),
    ('O-06',
     'A gripper that collects, carries and releases a small object on command',
     'An object is picked up, carried and released from the ground station',
     'T-09'),
]

CH2_SCOPE = [
    "In scope: the radio protocol of the donor aircraft and its "
    "specification; an Android ground station providing manual flight, live "
    "video and still capture; a browser flight trainer; the mechanical "
    "design of a replacement airframe; and the assembly of that airframe "
    "around the donor electronics.",

    "Out of scope: flight controller firmware of the team's own, which was "
    "specified but not started; autonomous flight, object detection and "
    "assisted positioning; iOS; and any flight beyond visual line of sight.",

    "Assumptions: the donor aircraft's behaviour is representative of the "
    "boards sold under the same model name, which the specification itself "
    "qualifies by documenting three distinct dialects; the pilot flies "
    "within sight of the aircraft; and a phone running Android is available "
    "as the ground station.",

    "Limitations that affect what the work can establish: no 3D printer was "
    "available during the project, so the replacement airframe exists as "
    "verified models and a 1:1 cardboard mock-up rather than printed parts; "
    "the donor board returns no telemetry, so no battery or altitude reading "
    "can be shown or checked; and flight observations were recorded by the "
    "team as notes rather than as instrumented logs.",
]

REQUIREMENTS = [
    ('FR-01',
     'Send a control frame to the aircraft every 40 ms while connected, '
     'whether or not the sticks are moving',
     'Frames leave the phone at 25 Hz for the duration of a connection; '
     'T-01'),
    ('FR-02',
     'Provide take-off, landing, emergency stop, flip and headless commands, '
     'with emergency stop taking precedence over any queued command',
     'Each control produces its documented action in flight; T-02'),
    ('FR-03',
     'Display the aircraft camera stream on the flight screen',
     'A continuous image is shown while the aircraft is powered and '
     'connected; T-03'),
    ('FR-04',
     'Capture a still from the stream and save it to the phone',
     'A saved file whose resolution matches the specification\u2019s 320 x 240; '
     'T-04'),
    ('FR-05',
     'Determine which board dialect the aircraft speaks at connection time '
     'rather than assuming one',
     'The dialect is identified from the aircraft\u2019s reply, or the '
     'mode-switch path is used when it is silent; T-01'),
    ('FR-06',
     'Warn the pilot when the aircraft stops answering',
     'The flight screen reports a lost link within 500 ms of the last reply; '
     'T-10'),
    ('FR-07',
     'Open and close a gripper on command',
     'Not implemented; the command set does not exist - see section 8.2; '
     'T-09'),
    ('NFR-01',
     'Control latency low enough that the pilot perceives no delay between '
     'stick and aircraft',
     'No delay perceptible to the pilot in flight; subjective, not '
     'instrumented; T-03'),
    ('NFR-02',
     'The ground station source passes static analysis without new defects',
     'No analyzer issues beyond the pre-existing baseline; T-10'),
    ('NFR-03',
     'The frame encoder agrees with the published protocol exactly',
     'Every published test vector reproduced, 0 mismatches; T-05'),
    ('NFR-04',
     'The trainer\u2019s control response matches the ground station\u2019s',
     'Trainer output encodes to the same wire values on the aircraft preset; '
     'T-06'),
    ('NFR-05',
     'A usable control range, flying from the application over the '
     'aircraft\u2019s Wi-Fi, for the intended short-distance transport task',
     'Distance in metres at which control or video is lost; T-07'),
]

CH3_CONSTRAINTS = [
    ('Budget', [
        "The project had no funds for a purpose-built flight controller, so a "
        "low-cost commercial quadcopter was used as the donor for both the "
        "protocol work and the electronics. This decision shaped everything "
        "that followed: the protocol had to be recovered rather than "
        "designed, and the aircraft\u2019s limitations became the system\u2019s "
        "limitations.",
    ]),
    ('No 3D printer', [
        "The replacement airframe was modelled parametrically and checked in "
        "software, but no part of it has been printed. A 1:1 cardboard "
        "mock-up was produced instead so the geometry could be handled and "
        "demonstrated.",
    ]),
    ('No telemetry from the donor board', [
        "Over one capture session the aircraft returned 422 replies, every "
        "one of them the same five bytes, with the battery around half "
        "charge. No battery or altitude value is carried, so the ground "
        "station deliberately shows no battery indicator rather than a "
        "fabricated one.",
    ]),
    ('No free command bits', [
        "Of the eight command bits in the control frame, seven carry "
        "documented commands and the eighth already means something on a "
        "sibling board. There is no room for gripper commands, which is why "
        "the gripper could not simply be added to the existing frame.",
    ]),
    ('Platform', [
        "The ground station targets Android. The aircraft\u2019s access point "
        "offers no internet, so Android routes traffic away from it unless "
        "the application pins its sockets to that network; this is a "
        "constraint imposed by the platform rather than by the aircraft.",
    ]),
    ('Time', [
        "The work was carried out over one semester, between 16 October and "
        "21 December 2026.",
    ]),
]

CH4_ARCHITECTURE = [
    "The system has two halves that share no code. The ground station runs "
    "on an Android phone; the aircraft is the donor quadcopter. They agree "
    "only on a wire protocol, and that protocol is the component that holds "
    "the project together.",

    "Figure 1 shows the path. The phone joins the aircraft's Wi-Fi access "
    "point and is handed an address by DHCP, with the aircraft as the "
    "gateway. From then on three streams run in parallel: control frames "
    "from the phone to UDP port 7099 every 40 ms; an RTSP session on TCP "
    "port 7070 carrying MJPEG video back to the phone; and the aircraft's "
    "own short reply, which carries no measurements and serves only as proof "
    "that the aircraft is alive.",

    "The control stream is a dead-man switch rather than a command queue: if "
    "the frames stop, the aircraft stops responding. That property drives "
    "the design of both sides - the phone must send continuously even when "
    "the pilot is not touching anything, and any firmware written for this "
    "contract must cut its motors when the frames stop.",

    "The flight trainer sits outside this loop entirely. It never connects "
    "to an aircraft; it exists so a pilot can learn the stick layout without "
    "risking one. Its only tie to the rest of the system is that it shares "
    "the protocol's test vectors, which is how its control response is held "
    "to the same values the ground station sends.",

    "The main design decision was to treat the protocol as a versioned "
    "contract with an executable copy of itself rather than as prose. Two "
    "people can read \u201cXOR of bytes 2 through 6\u201d and write two different "
    "checksums, and neither finds out until an aircraft ignores a pilot. The "
    "specification therefore ships with a reference encoder, a decoder and a "
    "generated set of test vectors, and every implementation in the project "
    "is tested against those vectors.",
]

CH4_HARDWARE = [
    "The donor aircraft is an E88 Pro quadcopter: four coreless motors, an "
    "integrated flight control board with a Wi-Fi module, and a camera "
    "mounted sideways in the nose. Its access point advertises the network "
    "name WIFI-UFO-8c4225, which names neither the manufacturer nor the "
    "model and is a trap for any client that selects its protocol by network "
    "name.",

    "Two different ranges are quoted for aircraft of this family, and they "
    "describe two different ways of flying it. The longer figure is for the "
    "handset that ships in the box, which has a radio of its own; this "
    "project does not use that handset, and nothing in this report applies "
    "to it. Every figure below is for the other case, which is the one this "
    "system is in: a phone joined to the aircraft\u2019s own Wi-Fi access point "
    "and flying it from the application. On that link the phone carries the "
    "control frames, the video and the replies, so the Wi-Fi reach is the "
    "whole reach of the system.",

    "For flying from the application, sellers put the Wi-Fi link at 30 to "
    "50 m for live video, some list 100 m, and at least one advertises "
    "1 km; the instruction manual gives 40 to 50 m (KBDFA, no date).",

    "These figures disagree by more than a factor of twenty, none states "
    "the conditions it was obtained under, and none comes from a source "
    "that can be held to it. That is the same problem the protocol work ran "
    "into, in a different place. They are recorded here as what is claimed, "
    "not as a property of the aircraft: the range of this system was not "
    "measured, and T-07 reports that rather than adopting one of these "
    "numbers.",

    "A replacement airframe for the same aircraft was designed so that the "
    "team would control the structure a gripper must mount to. Every "
    "dimension was measured on the donor with calipers rather than "
    "estimated. The design is parametric - a script writes the mesh files, "
    "so changing a dimension and regenerating produces new geometry - and it "
    "is accompanied by a check script that verifies not only that the meshes "
    "are sound but that the parts can actually be assembled: arms drop into "
    "their sockets, the cover clamps them, the battery slides in. That check "
    "exists because an earlier folding version passed a watertightness test "
    "and then turned out to be impossible to build.",

    "Figure 2 shows the modelled airframe as an exploded view: a two-part "
    "body with four separate arms. Four print plates and printer profiles "
    "are prepared in the hardware repository, but no part has been printed.",

    "For the demonstration and for handling the geometry, a 1:1 mock-up was "
    "cut from cardboard and foam board, and the donor aircraft's electronics "
    "- flight board, motors and propellers - were transferred into it. "
    "Figure 3 shows that assembly on the bench. It has not been flown.",
]

CH4_SOFTWARE = [
    "The ground station is a Flutter application. Its protocol layer is "
    "organised around one interface, DroneProtocol, with an implementation "
    "per drone family; a registry picks one from the Wi-Fi network name at "
    "connection time, and the E88 implementation is registered ahead of the "
    "generic one so that the more specific match wins. Adding another drone "
    "family means adding one class and one line. Figure 4 shows the flight "
    "screen the pilot sees.",

    "Within the E88 implementation, three board dialects are handled. The "
    "client does not assume which board it is talking to: it sends a "
    "heartbeat to UDP 7099 and waits. A reply proves a 7099 board and its "
    "first byte names the dialect; silence proves nothing, because one "
    "dialect never answers even when healthy, so the client falls through to "
    "a mode switch on UDP 8080 and lets the pilot judge from the sticks.",

    "Frame encoding is deliberately kept in a separate file with no Flutter "
    "dependency, so it can be tested without a drone, a phone or an "
    "emulator. Command flags are named constants per dialect rather than "
    "bare numbers, because the same bit does not mean the same thing across "
    "dialects: on one board 0x02 lands the aircraft gently and on another it "
    "cuts the motors.",

    "Commands queue rather than combine. An earlier version merged pending "
    "command bits with a bitwise OR, which meant that pressing take-off and "
    "then landing within ten frames put the value 0x03 on the wire - a value "
    "that appears in no dialect's table and that no firmware can interpret. "
    "Emergency stop pre-empts the queue instead of waiting behind it.",

    "A watchdog watches for the replies stopping. The reply carries no "
    "measurements, but it does prove the aircraft is alive, and that is "
    "exactly what a pilot cannot otherwise tell: without the watchdog the "
    "application sat at \u201cconnected\u201d with a confident-looking display while "
    "the aircraft was out of range or on its back. Dialects that never reply "
    "are left alone deliberately, because a warning that fires on every "
    "healthy flight teaches the pilot to ignore it.",

    "Two platform behaviours had to be designed around. Android marks the "
    "aircraft's access point unusable because it offers no internet and "
    "sends every packet over mobile data instead, reporting no error, so the "
    "application pins its sockets to the Wi-Fi network. Video recording "
    "needs a client-side muxer, because the media library's Android build "
    "ships with no muxers at all; the application assembles clips itself "
    "from the JPEG frames it already has.",

    "The flight trainer is a browser application with its own flight model "
    "and a controller built from two analogue sticks on an Arduino, read "
    "through Web Serial. It offers two control-feel presets: a forgiving one "
    "for a first flight and one that reproduces the ground station's "
    "response exactly, so that practice transfers to the aircraft. Figure 5 "
    "shows the trainer in use.",
]

DEV_LOG = [
    ('16 Oct 2026', 'First project description agreed: a drone that carries '
     'and releases small objects', 'Scope reviewed with the team',
     'Work divided into separate repositories'),
    ('17 Oct 2026', 'Repository family created: umbrella, ground station, '
     'firmware, hardware', 'Structure reviewed',
     'Software, aircraft and specification to be developed independently'),
    ('22 Oct 2026', 'Donor protocol recovered by reading the manufacturer\u2019s '
     'application and checked against live traffic',
     '422 replies captured in one session, every one identical and five '
     'bytes long; E-01',
     'Board has no telemetry; the ground station will show no battery '
     'indicator'),
    ('22 Oct 2026', 'Ground station: protocol auto-detection corrected, clip '
     'recording added, launcher icon',
     'Connection to the aircraft established and the sticks acted on it',
     'The network name WIFI-UFO must not be read as the generic dialect'),
    ('20 Dec 2026', 'Replacement airframe measured on the donor and modelled '
     'parametrically; assembly check script added',
     'An earlier folding frame passed a watertightness check and could not '
     'be assembled',
     'Folding design dropped; assembly now checked as well as geometry'),
    ('20 Dec 2026', 'Browser flight trainer with Arduino sticks built',
     'Flown by more than five visitors at Innovation Week 2026; E-06',
     'Trainer adopted for teaching the stick layout'),
    ('20 Dec 2026', 'Protocol raised to a versioned contract with a reference '
     'codec and shared test vectors',
     'A rounding difference between the reference and the ground station was '
     'found on two stick positions out of twelve; E-05',
     'The ground station\u2019s rounding, which has flown, was specified'),
    ('20 Dec 2026', 'Ground station: link watchdog, telemetry parsing and a '
     'command queue added',
     '92 protocol checks passed; static analysis unchanged from baseline; '
     'E-05, E-07',
     'Taken as the final version evaluated in this report'),
    ('Dec 2026', 'Donor electronics transferred into the cardboard airframe',
     'Assembly completed on the bench; E-03', 'Flight deferred; not flown'),
]

CH5_PROTOTYPE = [
    "Three physical states of the aircraft existed during the project. The "
    "first was the donor E88 Pro in its original form, which is what the "
    "protocol work and all flight testing used. The second is the modelled "
    "replacement airframe, which exists as verified geometry and print "
    "plates but has never been printed. The third, shown in Figure 3, is the "
    "cardboard and foam airframe carrying the donor aircraft's flight board, "
    "motors and propellers; it was assembled but has not been flown.",

    "The final version evaluated in this report is therefore the ground "
    "station application together with the unmodified donor aircraft. That "
    "is the combination described in Chapter 6 and tested in Chapter 7. The "
    "unfinished features are the gripper, which was not built, and the "
    "replacement airframe, which was not flown.",
]

CH6_ENVIRONMENT = [
    "The ground station is built with Flutter 3.50.3 and Dart 3.14, targeting "
    "Android. Its significant dependencies are media_kit with its Android "
    "video libraries, which plays the aircraft's RTSP stream through FFmpeg; "
    "provider for state; network_info_plus for the Wi-Fi network name and "
    "gateway address; permission_handler; path_provider and gal for saving "
    "captures; sensors_plus for the tilt control mode; and wakelock_plus to "
    "keep the screen alive in flight.",

    "Two configuration values matter more than the rest. The control period "
    "is 40 ms, giving the 25 Hz the aircraft expects; sending more slowly "
    "makes the aircraft treat the link as lost. The link watchdog reports a "
    "quiet link after 500 ms without a reply, which is the same threshold "
    "the specification sets for an aircraft to stop trusting stale stick "
    "values.",

    "The flight trainer needs only a browser; Web Serial, used to read the "
    "Arduino, exists in Chrome and Edge but not in Firefox or Safari, so the "
    "trainer falls back to keyboard and gamepad there. The reference codec "
    "and its tests need only a Python interpreter.",
]

CH6_BUILD = [
    "The system was assembled in the order the dependencies required. The "
    "protocol was established first, because nothing else could be written "
    "without it; the ground station was built against it and tested on the "
    "aircraft; the trainer and the airframe followed independently.",

    "The integration step that mattered was making the protocol testable. "
    "The specification was given a version number and an executable copy of "
    "itself - a reference encoder and decoder, and a generated file of test "
    "vectors - and the ground station and trainer each keep a copy of those "
    "vectors and assert that their own encoders reproduce them. Continuous "
    "integration runs all three sets on every push. The first run disagreed "
    "with the reference on two stick positions out of twelve, both exact "
    "halves, because Python rounds .5 to the nearest even number where Dart "
    "rounds away from zero. The ground station's behaviour had flown, so the "
    "reference was corrected to match it rather than the other way round.",

    "One change from the original design was forced during integration. The "
    "specification had proposed carrying gripper commands in the control "
    "frame's flags byte; on inspection of the implemented dialects, seven of "
    "the eight bits carry documented commands and the eighth already means "
    "\u201carm motors\u201d on a sibling board. The proposal was withdrawn and "
    "recorded as an open design question with two alternatives.",

    "Operating the system is short: power the aircraft, join its Wi-Fi "
    "network from the phone, open the application and press Connect. The "
    "application reports the dialect it detected and shows the camera image "
    "when the link is up; the indicator at the top left of the flight screen "
    "is green while the aircraft is answering. The complete installation, "
    "configuration and reproduction procedure is in Appendix A.2.",
]

CH6_LOGIC_BEFORE = [
    "Everything the ground station sends the aircraft goes in the nine bytes "
    "set out in Figure 6. Five of them carry the pilot: four stick axes and "
    "a byte of command bits. Two mark the start of a frame and one marks its "
    "end, so a receiver can find a frame in a stream it joined midway. The "
    "remaining byte is a checksum over the five that change, which is the "
    "only protection the frame has against a corrupted packet being flown.",
]

CH6_LOGIC = [
    "The encoder for that frame is reproduced in "
    "Figure 7, from lib/protocol/e88_frame.dart in the ground station. It "
    "takes the four axis values and the command flags, computes the "
    "checksum over bytes 2 to 6 and returns the nine bytes that go onto the "
    "wire. It has no Flutter dependency, which is what allows it to be "
    "tested against the shared vectors without a device.",
]

CODE_LISTING = """Uint8List encodeLegacyFrame({
  required int roll,
  required int pitch,
  required int throttle,
  required int yaw,
  int flags = 0,
}) {
  final frame = Uint8List.fromList([
    0x03, 0x66, roll, pitch, throttle, yaw, flags, 0, 0x99,
  ]);
  frame[7] = roll ^ pitch ^ throttle ^ yaw ^ flags;
  return frame;
}"""

CH6_LOGIC_AFTER = [
    "The axis bytes are clamped to the range 1 to 255 with 128 as neutral, "
    "and zero is never transmitted. Error handling lives one level up: the "
    "socket layer reports a failed send to the diagnostics log rather than "
    "throwing, because a control loop running 25 times a second must not "
    "stop on a single dropped packet.",
]

CH7_SETUP = [
    "The version tested is the ground station at commit a3957d5 on the main "
    "branch, flown against the unmodified donor E88 Pro quadcopter. The "
    "phone joined the aircraft's own Wi-Fi access point; no other network "
    "was involved. Flights were carried out indoors by the team during "
    "December 2026.",

    "Acceptance criteria were fixed before the observations were made and "
    "are stated in Table 2 against each requirement. The protocol and static "
    "analysis checks (T-05, T-06, T-10) were run on 20 December 2026 and "
    "their output is reproducible by anyone with the repositories; the "
    "flight observations (T-01 to T-04) were made by the team during flight "
    "and recorded as notes, with the exception of T-04, which produced a "
    "file that survives as evidence.",

    "The distinction matters for reading the results that follow. The "
    "software checks are measurements with a count attached. The flight "
    "results are observations without instrumentation: they establish that a "
    "control acted, not how quickly or how reliably across many attempts.",
]

TEST_PLAN = [
    ('T-01', 'FR-01, FR-05',
     'Join the aircraft\u2019s Wi-Fi network, connect from the application and '
     'move the sticks',
     'The aircraft responds to stick movement and the detected dialect is '
     'reported'),
    ('T-02', 'FR-02',
     'In flight, operate take-off, landing, emergency stop, flip and '
     'headless',
     'Each control produces its documented action'),
    ('T-03', 'FR-03, NFR-01',
     'With the aircraft powered and connected, observe the camera image '
     'during flight',
     'A continuous image, with no delay perceptible to the pilot'),
    ('T-04', 'FR-04',
     'Capture a still with the photo control and inspect the saved file',
     'A file is saved at 320 x 240 pixels, the camera resolution in the '
     'specification'),
    ('T-05', 'NFR-03',
     'Run the protocol conformance checks of the reference, the ground '
     'station and the trainer',
     'Every vector reproduced; 0 mismatches'),
    ('T-06', 'NFR-04',
     'On the \u201cAs the aircraft\u201d preset, encode the trainer\u2019s stick output '
     'and compare with the shared vectors',
     'Trainer output reproduces the ground station\u2019s wire values'),
    ('T-07', 'NFR-05',
     'With the phone joined to the aircraft\u2019s Wi-Fi and flying from the '
     'application, not from the bundled handset, fly away from the operator '
     'until control or video is lost and measure the distance',
     'Distance in metres at which the Wi-Fi link fails'),
    ('T-08', 'O-05',
     'Fly the replacement airframe carrying the donor electronics under the '
     'ground station',
     'Controlled flight under the ground station'),
    ('T-09', 'FR-07, O-06',
     'Pick up, carry and release a small object from the ground station',
     'The object is collected, carried and released on command'),
    ('T-10', 'FR-06, NFR-02',
     'Run static analysis on the ground station and compare with the '
     'baseline before the final changes',
     'No analyzer issues beyond the pre-existing baseline'),
    ('T-11', 'O-04',
     'Observe visitors flying the trainer at a public demonstration',
     'No acceptance criterion was defined before the demonstration'),
]

TEST_RESULTS = [
    ('T-01',
     'The link was established and the aircraft responded to the sticks. '
     'Before the auto-detection fix of 22 October the application selected '
     'the wrong dialect and several attempts were needed; afterwards the '
     'connection succeeded. The number of attempts was not recorded.',
     'E-02', 'Pass'),
    ('T-02',
     'Take-off, landing, emergency stop, flip and headless each produced '
     'their action on the aircraft.',
     'E-02', 'Pass'),
    ('T-03',
     'The camera image was shown continuously during flight. No delay '
     'between stick and image was perceptible to the pilot. Latency was not '
     'instrumented.',
     'E-02', 'Pass'),
    ('T-04',
     'A still was captured through the application and saved. The file '
     'measures 320 x 240 pixels, matching the camera resolution recorded in '
     'the specification.',
     'E-04', 'Pass'),
    ('T-05',
     '278 checks passed with 0 mismatches: 156 in the Python reference, 92 '
     'in the Dart ground station and 30 in the JavaScript trainer.',
     'E-05', 'Pass'),
    ('T-06',
     '30 checks passed. On the aircraft preset the trainer passes the stick '
     'position through unchanged, and its encoded output matches the shared '
     'vectors.',
     'E-05', 'Pass'),
    ('T-07',
     'Not performed. No range measurement was made. The published figures '
     'for flying this model from an application disagree by more than a '
     'factor of twenty (section 4.2) and cannot stand in for one.',
     '-', 'Not tested'),
    ('T-08',
     'Not performed. The airframe was assembled with the donor electronics '
     'but has not been flown.',
     'E-03', 'Not tested'),
    ('T-09',
     'Cannot be performed. The gripper was not built, and the control frame '
     'has no free command bits to drive one.',
     '-', 'Blocked'),
    ('T-10',
     '12 analyzer issues, identical in number and kind to the baseline taken '
     'before the final changes. All 12 are deprecation notices produced by a '
     'newer Flutter SDK than the project targets; none originates in project '
     'logic.',
     'E-07', 'Pass'),
    ('T-11',
     'More than five visitors flew the trainer at Innovation Week 2026 at '
     'Ala-Too College. No criterion was set and no measurements were taken, '
     'so this is a demonstration rather than a test.',
     'E-06', 'Not tested'),
]

CH7_SUMMARY = [
    "Eleven tests were planned and eight were executed. Seven passed, none "
    "failed, one is blocked and three were not tested.",

    "The principal measured outcomes are these. The 278 test vectors "
    "published with the specification were reproduced by three independent "
    "implementations with no mismatch. That is evidence that the three "
    "implementations agree with the written contract on the cases those "
    "vectors cover; it is not a claim that the specification describes "
    "every board sold under this model name. A still captured through the "
    "application measured 320 x 240 pixels, matching the resolution the "
    "specification records for the camera, which confirms the video path end "
    "to end from the aircraft's sensor to a file on the phone. Static "
    "analysis of the ground station reported 12 issues, the same count as "
    "the baseline, all of them SDK deprecation notices.",

    "The unresolved items are the control range, which was never measured; "
    "the flight of the replacement airframe, which was assembled but not "
    "flown; and the gripper, which does not exist. No test failed, but that "
    "should be read alongside the fact that the three untested items are the "
    "ones that would have been hardest to pass. The full records are in "
    "Appendix B.",
]

CH8_ASSESSMENT = [
    "O-01, the open control contract, was met. Three independent "
    "implementations reproduce every published vector (T-05), and the "
    "specification carries a version number and a changelog so that a change "
    "to it has to be adopted deliberately rather than discovered in flight.",

    "O-02, flying the aircraft from the ground station, was met. Stick input "
    "and every flight command produced their action on the aircraft (T-01, "
    "T-02). The evidence is observational rather than instrumented, so the "
    "objective is met in the sense that the controls work, not in any sense "
    "that quantifies how reliably.",

    "O-03, live video and still capture, was met, and T-04 is the strongest "
    "single piece of hardware evidence in the project because it produced a "
    "file whose properties could be checked against the specification rather "
    "than a recollection of what was seen.",

    "O-04, a trainer that matches the aircraft, was met at the level of "
    "control response (T-06). Whether practice on it transfers to flying the "
    "real aircraft was not studied; the demonstration at Innovation Week "
    "(T-11) shows interest, not transfer.",

    "O-05, an airframe under the team's own control, was partly met. The "
    "geometry was measured, modelled and checked for assembly, and a 1:1 "
    "airframe was built and fitted with the donor electronics - but it has "
    "not flown (T-08), so the objective's criterion is not satisfied.",

    "O-06, the gripper, was not met. Nothing was built and the test is "
    "blocked rather than failed, because the precondition - a way to command "
    "a gripper at all - does not exist.",
]

CH8_FINDINGS = [
    "The result worth carrying forward is methodological. The protocol was "
    "established by reading the manufacturer's own application and then "
    "confirming the constants against live traffic, after two attempts built "
    "from published notes had failed. Reading the software that already "
    "speaks a protocol proved more reliable than any second-hand "
    "description of it, and the specification records how it was determined "
    "for that reason. The published studies of these aircraft reach their "
    "findings the same way: Schiller et al. (2023) recover a link by "
    "analysing the manufacturer's own software and hardware rather than by "
    "inference, and Gordon et al. (2019) work directly against the aircraft "
    "in front of them. What differs is the purpose. Those studies read a "
    "protocol in order to report what is wrong with it; this project "
    "published the interface so that something could be built on it, which "
    "is why the specification here ships with a codec and test vectors "
    "rather than with a list of weaknesses.",

    "Treating the specification as executable paid for itself immediately. "
    "The first run of the shared vectors exposed a rounding difference "
    "between the reference and the ground station on two stick positions out "
    "of twelve - a one-count difference, invisible in flight and completely "
    "visible in a frame comparison. Nobody would have found it by reading "
    "two implementations side by side.",

    "The outcome that differed most from expectation was the gripper. The "
    "project was conceived around it, and the specification originally "
    "assumed its commands could be added to the control frame's flags byte. "
    "Examining the three dialects showed that seven of the eight bits are "
    "taken and the eighth is used by a sibling board, so the premise was "
    "wrong. This is a consequence of the budget constraint: building on a "
    "donor protocol means inheriting its limits, and this one has no room "
    "left. Two alternatives are recorded in the specification - extending "
    "the frame with a length marker, as one dialect already does, or a "
    "separate command channel - and the first is preferred because it keeps "
    "one dead-man switch to reason about. The published gripper work does "
    "not face this question at all. Hingston et al. (2020), and the "
    "mechanisms surveyed by Saunders, Saeedi and Li (2024) and by Meng et "
    "al. (2022), are mounted on aircraft whose command set their designers "
    "own, so a new actuator is a new message. On a donor aircraft the "
    "mechanical design is the easy half; the command to drive it is the "
    "part that has to be invented.",

    "A second trade-off concerns the donor aircraft's silence. Because the "
    "board reports no battery level, the honest choice was to show nothing "
    "rather than a plausible number, and to use the reply only as proof of "
    "life. The cost is that a pilot cannot see the charge; the benefit is "
    "that nothing on the display is invented. The same reasoning removed a "
    "signal-strength indicator that three protocol implementations had been "
    "reporting as a fixed full-strength value whatever the link was doing.",

    "The evaluation has clear limits, and they are sharper than those of "
    "the published work this report draws on. Flight results rest on team "
    "observation without logs, so they establish that a control acted but "
    "not how consistently; a single flight and twenty flights would have "
    "produced the same entry in Table 5. Schiller et al. (2023) report what "
    "they found as counts, under stated conditions; nothing here is counted "
    "that way except the protocol checks. Latency was judged by eye. The "
    "control range was never measured, which matters because the intended "
    "task is transport over a distance and no distance was established, and "
    "the published figures for this aircraft are too inconsistent to borrow. All "
    "flying was done indoors with one aircraft and one phone model, so "
    "nothing here speaks to other boards, other phones, wind or interference.",

    "Finally, the system limits. The aircraft flies and carries nothing; the "
    "airframe that a gripper would mount to has been built but not flown; "
    "and the firmware that would send real telemetry and drive a servo has "
    "been specified but not started. What exists is a verified foundation "
    "and a flying ground station, not the carrying drone the project set out "
    "to produce.",
]

CH9_CONCLUSION = [
    "The project set out to build a drone that collects, carries and "
    "releases a small object, and to solve the problem that stands in the "
    "way of extending a low-cost aircraft at all: an undocumented control "
    "interface.",

    "That second problem was solved. The donor aircraft's protocol was "
    "recovered, verified against live traffic and published as a versioned "
    "contract with a reference implementation and test vectors that three "
    "independent implementations reproduce without a mismatch (T-05). A "
    "ground station built on that contract flies the aircraft with working "
    "sticks, take-off, landing and emergency stop, and shows live video from "
    "which a still was captured and verified at 320 x 240 pixels (T-01 to "
    "T-04). A flight trainer matches the ground station's control response "
    "(T-06), and a replacement airframe was measured, modelled, checked for "
    "assembly and built.",

    "The project's defining feature was not achieved. The gripper does not "
    "exist, and the work established that it cannot be commanded through the "
    "frame the project originally intended to use. The built airframe has "
    "not been flown, and the control range of the system was never measured, "
    "so the carrying task the project is named for remains unevaluated.",
]

CH9_FUTURE = [
    "Decide how a gripper is commanded. This is the first step because "
    "everything mechanical waits on it, and section 8.2 explains why the "
    "original plan does not work. The specification records two options; "
    "extending the control frame with a length marker is preferred. The test "
    "that would establish the decision is an aircraft that acts on a gripper "
    "command sent from the ground station, which cannot be run until the "
    "firmware exists.",

    "Fly the airframe that has been built. It is assembled with the donor "
    "electronics and awaits a flight test (T-08). Until it flies, the "
    "mechanical work is unproven, and a gripper mounted to an unflown "
    "airframe would confound two unknowns at once.",

    "Measure the control range (T-07). This is a short test - fly away from "
    "the operator until control or video drops and record the distance - and "
    "it is the measurement the intended transport task most obviously needs.",

    "Instrument the flight tests. Recording the control stream and the "
    "aircraft's replies during a flight would turn the observations in Table "
    "5 into measurements, and would let latency and packet loss be reported "
    "rather than judged by eye.",

    "Write the flight controller firmware. The interface it must honour is "
    "already fixed, tested and published, and sending real battery and "
    "altitude in the long reply layout would make the existing battery "
    "indicator work with no change to the application. This is the largest "
    "remaining piece and the one that turns the donor aircraft into an "
    "aircraft of the team's own.",
]

REFERENCES = [
    "Android Developers (2026) ConnectivityManager. Available at: "
    "https://developer.android.com/reference/android/net/ConnectivityManager "
    "(Accessed: 20 December 2026).",

    "Flutter (2026) Flutter documentation. Available at: "
    "https://docs.flutter.dev/ (Accessed: 20 December 2026).",

    "Gordon, J., Kraj, V., Hwang, J.H. and Raja, A. (2019) \u2018A security "
    "assessment for consumer WiFi drones\u2019, 2019 IEEE International "
    "Conference on Industrial Internet (ICII). Orlando, FL, 11\u201312 November. "
    "Piscataway, NJ: IEEE, pp. 1\u20135.",

    "Hingston, L., Mace, J., Buzzatto, J. and Liarokapis, M.V. (2020) "
    "\u2018Reconfigurable, adaptive, lightweight grasping mechanisms for aerial "
    "robotic platforms\u2019, 2020 IEEE International Symposium on Safety, "
    "Security, and Rescue Robotics (SSRR). Abu Dhabi, 4\u20136 November. "
    "Piscataway, NJ: IEEE. doi: 10.1109/SSRR50563.2020.9292581.",

    "KBDFA (no date) E88 Pro WiFi FPV drone instruction manual. Available "
    "at: https://manuals.plus/kbdfa/e88-pro-wifi-fpv-drone-manual "
    "(Accessed: 21 December 2026).",

    "media_kit (2026) media_kit: a library for Flutter and Dart. Available "
    "at: https://pub.dev/packages/media_kit (Accessed: 20 December 2026).",

    "Meng, J., Buzzatto, J., Liu, Y. and Liarokapis, M. (2022) \u2018On aerial "
    "robots with grasping and perching capabilities: a comprehensive "
    "review\u2019, Frontiers in Robotics and AI, 8, article 739173. "
    "doi: 10.3389/frobt.2021.739173.",

    "Saunders, J., Saeedi, S. and Li, W. (2024) \u2018Autonomous aerial robotics "
    "for package delivery: a technical review\u2019, Journal of Field Robotics, "
    "41(1), pp. 3\u201349. doi: 10.1002/rob.22231.",

    "Schiller, N., Chlosta, M., Schloegel, M., Bars, N., Eisenhofer, T., "
    "Scharnowski, T., Domke, F., Sch\u00f6nherr, L. and Holz, T. (2023) \u2018Drone "
    "security and the mysterious case of DJI\u2019s DroneID\u2019, Proceedings of the "
    "Network and Distributed System Security Symposium (NDSS 2023). San "
    "Diego, CA, 27 February \u2013 3 March. Reston, VA: Internet Society.",
]

APPENDIX_A1 = [
    "All source is public on GitHub. The versions below are the ones the "
    "results in Chapter 7 were produced from.",
]

SOURCE_TABLE = [
    ('Umbrella: specification and reference codec',
     'github.com/AmanTugolbekov/Hyperion', '51d8d13',
     'docs/PROTOCOL.md, reference/frame.py, reference/vectors.json'),
    ('Ground station (tested version)',
     'github.com/AmanTugolbekov/Hyperion_drone_controller_app', 'a3957d5',
     'lib/protocol/e88_frame.dart, lib/protocol/e88_protocol.dart, '
     'tool/check_protocol.dart'),
    ('Flight trainer',
     'github.com/AmanTugolbekov/Hyperion_drone_simulator', 'a12a188',
     'js/input.js, js/physics.js, tools/test_input.mjs'),
    ('Airframe',
     'github.com/AmanTugolbekov/Hyperion_drone_hardware', '2abd8b8',
     'e88/gen_stl.py, e88/check_print.py, e88/print/'),
    ('Firmware (specification only, not started)',
     'github.com/AmanTugolbekov/Hyperion_drone_firmware', 'ac4ea14',
     'README.md'),
]

APPENDIX_A2_INTRO = [
    "This is the complete procedure for taking the supplied sources to a "
    "running, testable system. Section 6.2 gives the overview and points "
    "here.",
]

APPENDIX_A2_STEPS = [
    ("Prerequisites.", [
        "An Android phone, Android 8 or later, with developer mode enabled.",
        "Flutter 3.50.3 or later with the Android toolchain, verified with "
        "flutter doctor.",
        "Python 3.8 or later, for the reference codec and its tests.",
        "Node.js 18 or later, for the trainer's tests.",
        "An E88 Pro quadcopter with a charged battery.",
    ]),
    ("Build and install the ground station.", [
        "git clone https://github.com/AmanTugolbekov/Hyperion_drone_controller_app",
        "cd Hyperion_drone_controller_app && git checkout a3957d5",
        "flutter pub get",
        "flutter build apk --release",
        "flutter install   (with the phone connected over USB)",
    ]),
    ("Run the protocol checks.", [
        "In the ground station: dart tool/check_protocol.dart - expect "
        "\u201cok - 92 checks against protocol 1.0\u201d.",
        "In the umbrella repository: python3 reference/test_frame.py - expect "
        "\u201cok - 156 checks\u201d.",
        "In the trainer: node tools/test_input.mjs - expect \u201cok - 30 protocol "
        "checks against version 1.0\u201d.",
    ]),
    ("Connect to the aircraft.", [
        "Power the aircraft and wait for its Wi-Fi network, WIFI-UFO-8c4225, "
        "to appear.",
        "Join that network from the phone. Android will report that it has "
        "no internet; accept and stay connected.",
        "Open the application and press Connect. It reports the detected "
        "dialect in its log.",
        "Correct operation: the indicator at the top left of the flight "
        "screen is green and the camera image appears.",
    ]),
    ("Rerun the reported tests.", [
        "T-05, T-06 and T-10 are the commands in step 3 plus flutter "
        "analyze; their output is the evidence.",
        "T-01 to T-04 are flight observations: connect as in step 4, move "
        "the sticks, operate each flight control, then use the photo control "
        "and check that the saved file is 320 x 240 pixels.",
        "Records are collected in Appendix B.",
    ]),
]

EVIDENCE_LOG = [
    ('E-01', 'Protocol work',
     'docs/PROTOCOL.md, section 8, umbrella repository',
     'Capture session of 22 Oct 2026: 422 replies from the aircraft, all '
     'identical and five bytes long, battery near half charge'),
    ('E-02', 'T-01, T-02, T-03',
     'Team flight notes, December 2026',
     'Indoor flights of the donor aircraft; controls and video observed. No '
     'instrumented log was retained'),
    ('E-03', 'T-08', 'figures/fig_assembly_bench.jpg; build video, 21 s',
     'The cardboard and foam airframe assembled with the donor flight board, '
     'motors and propellers, on the bench. Not flown'),
    ('E-04', 'T-04', 'figures/fig_camera_capture.jpg',
     'Still captured through the application from the aircraft camera, '
     '320 x 240 px, December 2026'),
    ('E-05', 'T-05, T-06',
     'CI workflow runs, 20 Dec 2026; protocol.yml and input.yml',
     '156 + 92 + 30 conformance checks, 0 mismatches'),
    ('E-06', 'T-11', 'Demonstration record, Innovation Week 2026',
     'More than five visitors flew the trainer at Ala-Too College. No '
     'measurements taken'),
    ('E-07', 'T-10', 'flutter analyze output, 20 Dec 2026',
     '12 issues before and after the final changes; all SDK deprecation '
     'notices'),
]

APPENDIX_B2 = [
    "Figure 8 is the still captured through the application from the "
    "aircraft\u2019s camera. Its resolution is "
    "the evidence for T-04: 320 x 240 pixels is the camera resolution "
    "recorded in the protocol specification, which confirms that the image "
    "reaching the saved file comes from the aircraft and is not rescaled by "
    "the application.",

    "Figure 9 is taken from the recording of the airframe being built and "
    "shows the cardboard structure before the donor electronics were fitted "
    "(E-03). Figure 10 is taken from the recording of the flight trainer in "
    "use and shows the Arduino stick controller driving it (E-06).",
]

DEMO_LINKS = [
    ('Flight trainer, runs in a browser',
     'https://amantugolbekov.github.io/Hyperion_drone_simulator/'),
    ('Protocol specification',
     'https://github.com/AmanTugolbekov/Hyperion/blob/main/docs/PROTOCOL.md'),
    ('Reference codec and test vectors',
     'https://github.com/AmanTugolbekov/Hyperion/tree/main/reference'),
]
