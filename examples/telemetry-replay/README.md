# Offline telemetry replay

A sensor reading from 12:00:59 arrives at 12:02:14. The device retries it, and a malformed timestamp follows. A receive-time counter counts all three arrivals in 12:02. The reference replay uses the original event time, deduplicates by event ID and quarantines the malformed reading. Repeating the input leaves state unchanged.

Run from the repository root with Python 3.10 or newer:

```sh
python3 examples/telemetry-replay/replay.py
```

Expected output:

```text
Naive receive-time counts: {'12:00 UTC': 1, '12:01 UTC': 1, '12:02 UTC': 3}
Replay event-time counts: {'12:00 UTC': 2, '12:01 UTC': 1}
Late batch: 1 accepted, 1 duplicate ignored, 1 invalid quarantined.
Second replay: 0 new accepted events; stored state unchanged.
```

This synthetic fixture runs offline using only Python's standard library. It demonstrates the checks in the [REI Skills event-time guide](https://skills.rootcastle.com/wiki/telemetry-event-time/). It does not call a model or measure a production system, nor is it a production ingestion implementation.
