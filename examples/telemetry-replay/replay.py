"""Synthetic, offline telemetry replay for Python 3.10+. Nothing installed or contacted."""
from collections import Counter
from datetime import datetime, timezone

baseline = [("a", "12:00:00", "12:00:01"), ("b", "12:01:00", "12:01:01")]
retries = [("c", "12:00:59", "12:02:14"), ("c", "12:00:59", "12:02:15"),
           ("d", "not-a-time", "12:02:16")]

def bucket(value):
    stamp = datetime.strptime(value, "%H:%M:%S").replace(tzinfo=timezone.utc)
    return stamp.strftime("%H:%M UTC")

def naive(rows):
    return dict(sorted(Counter(bucket(received) for _, _, received in rows).items()))

def replay(rows, accepted, quarantined):
    counts = Counter()
    for event_id, occurred, _ in rows:
        try:
            minute = bucket(occurred)
        except ValueError:
            if event_id not in quarantined:
                quarantined.add(event_id)
                counts["invalid"] += 1
            continue
        if event_id in accepted:
            counts["duplicate"] += 1
            continue
        accepted[event_id] = minute
        counts["accepted"] += 1
    return counts

accepted = {}
quarantined = set()
assert replay(baseline, accepted, quarantined) == {"accepted": 2}
assert dict(Counter(accepted.values())) == {"12:00 UTC": 1, "12:01 UTC": 1}
first = replay(retries, accepted, quarantined)
buckets = dict(sorted(Counter(accepted.values()).items()))
assert first == {"accepted": 1, "duplicate": 1, "invalid": 1}
assert accepted["c"] == "12:00 UTC"
assert buckets == {"12:00 UTC": 2, "12:01 UTC": 1}
assert quarantined == {"d"}
snapshot = (accepted.copy(), quarantined.copy())
assert replay(baseline + retries, accepted, quarantined).get("accepted", 0) == 0
assert (accepted, quarantined) == snapshot
print("Naive receive-time counts:", naive(baseline + retries))
print("Replay event-time counts:", buckets)
print("Late batch: 1 accepted, 1 duplicate ignored, 1 invalid quarantined.")
print("Second replay: 0 new accepted events; stored state unchanged.")
