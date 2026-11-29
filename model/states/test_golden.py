"""Golden test: every state module must reproduce its verified figures within $1 a month.

Fixtures: data/fifty-state/tier-50-2026-09-05.json (s1 = equal time, s2 = payor 122 overnights), the
verified fact pattern in model/states/__init__.py. Georgia is held out of tier-50 and so has no fixture.

The old record did not use one convention for every state. Where it read the facts differently from the
engine's conventions (premiums excluded, its own net incomes), the test re-runs the module ON THE
RECORD'S READING, so it checks the transcription, not the convention. Those readings, and any fixture
the old record got wrong, live in data/fifty-state/engine-fixture-notes-2026-11-28.json, each with a
reason and source. Production figures always use the engine's conventions.
Run: .venv/bin/python model/states/test_golden.py   (exit 1 on any miss; prints coverage)
"""
import dataclasses
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))
import states  # noqa: E402

TIER = os.path.join(ROOT, "data", "fifty-state", "tier-50-2026-09-05.json")
NOTES = os.path.join(ROOT, "data", "fifty-state", "engine-fixture-notes-2026-11-28.json")
TOL = 1.00


def check():
    """Yield (state, key, got, want, ok, extra) for every fixture check; key is None when a state has no
    fixture. Shared by main() and model/compare.py, which flags a state from this result (added 2026-11-29).
    A state with no tier-50 row (Georgia) is checked when a notes file gives it a `corrected` fixture."""
    fixtures = {r["state"]: r for r in json.load(open(TIER))}
    notes = {}
    for f in sorted(glob.glob(NOTES.replace("2026-11-28", "*"))):  # one notes file per fixing agent
        notes.update(json.load(open(f)))
    for name, mod in sorted(states.modules().items()):
        fx = fixtures.get(name)
        note = notes.get(name, {})
        if not fx and "corrected" not in note:
            yield name, None, None, None, None, ""
            continue
        for key, inp in (("s1", states.S1), ("s2", states.S2)):
            reading = note.get("record_reading", {}).get(key, note.get("record_reading_both", {}))
            run = dataclasses.replace(inp, **reading) if reading else inp
            want = note.get("corrected", {}).get(key, fx[key] if fx else None)
            got = mod.monthly(run)
            ok = want is not None and abs(got - want) <= TOL
            extra = " (record reading)" if reading else ""
            extra += " (corrected fixture)" if key in note.get("corrected", {}) else ""
            yield name, key, got, want, ok, extra


def status():
    """{state: 'ok' | 'MISMATCH' | 'NOFIXTURE'}."""
    out = {}
    for name, key, _got, _want, ok, _extra in check():
        if key is None:
            out[name] = "NOFIXTURE"
        elif not ok:
            out[name] = "MISMATCH"
        else:
            out.setdefault(name, "ok")
    return out


def main():
    fails = 0
    per = {}
    for name, key, got, want, ok, extra in check():
        if key is None:
            print(f"  NOFIXTURE {name}")
            continue
        per[name] = per.get(name, True) and ok
        fails += not ok
        tag = "ok  " if ok else "FAIL"
        shown = f"{want:10.2f}" if want is not None else "      none"
        print(f"  {tag} {name:22} {key} got {got:10.2f} want {shown}{extra}")
    print(f"{sum(per.values())} of {len(per)} fixture states pass both; {len(states.modules())} modules; "
          f"{fails} miss(es)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
