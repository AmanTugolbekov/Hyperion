# Reference implementation

The executable half of [`docs/PROTOCOL.md`](../docs/PROTOCOL.md).

| File | What it is |
|---|---|
| [`frame.py`](frame.py) | Encoder, decoder and command gate for all three dialects |
| [`vectors.json`](vectors.json) | Test vectors, generated from `frame.py` |
| [`generate_vectors.py`](generate_vectors.py) | Regenerates `vectors.json` |
| [`test_frame.py`](test_frame.py) | Checks `frame.py` against the vectors |

```bash
python3 reference/test_frame.py        # no dependencies, no test framework
```

## Why this exists

The protocol document is the contract between four repositories, and prose is
a poor contract: two people can read "XOR of bytes 2 through 6" and write two
different checksums, and neither finds out until an aircraft ignores a pilot.

So the constants live here as well, and `vectors.json` is what the other
repositories actually test against:

- the **ground station** keeps a copy at
  `test/protocol/vectors.json` and asserts its encoder reproduces every frame
  in it;
- the **firmware**, when it exists, must pass the same vectors before it is
  flown.

A client and a firmware that both pass these vectors agree with each other by
construction, without either having read the other's code.

## Changing the protocol

1. Edit `frame.py`.
2. Run `python3 reference/generate_vectors.py` and commit the regenerated
   `vectors.json`.
3. Update `docs/PROTOCOL.md`, including its changelog and version number.
4. Copy `vectors.json` into the dependent repositories and run their tests.

Step 4 is deliberately manual. A breaking change should be felt as work in
every repository that depends on it, rather than appearing silently.

## What is not here

No sockets, no threads, no retry logic. This encodes and decodes bytes and
nothing else; the ground station and the firmware own their own transport. The
one piece of behaviour it does model is `CommandGate`, because the rule for
telling repeats apart from a second press is easy to get subtly wrong and
cheap to pin down in a test.
