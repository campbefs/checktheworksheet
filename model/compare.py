"""Compare every state's presumptive base support at any incomes. Added 2026-11-28 (fifty-state engine).

    .venv/bin/python model/compare.py --payor 201000 --recip 29640 --nights 182
    .venv/bin/python model/compare.py --payor 201000 --recip 29640 --nights 122 --kids 5 8 14

Prints every state with a module, ranked highest first, then Massachusetts's rank and the median of the
other states. Monthly and weekly. A state whose module carries a MISMATCH or CAP_NOTE is marked, so a
figure that has not passed its golden test is never read as verified.
"""
import argparse
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import states  # noqa: E402


def table(inp):
    # Flags come from the golden test itself (2026-11-29), not from module docstrings, which kept MISMATCH
    # notes after round 2 resolved them. "cap": the state's schedule stops below these incomes.
    import states.test_golden as golden
    gold = golden.status()
    rows = []
    for name, mod in states.modules().items():
        g = gold.get(name, "NOFIXTURE")
        flag = " ".join(f for f in (g if g != "ok" else "", "cap" if getattr(mod, "CAP_NOTE", "") else "") if f)
        rows.append(dict(state=name, monthly=mod.monthly(inp), flag=flag))
    return sorted(rows, key=lambda r: -r["monthly"])


def summary(inp, home="Massachusetts"):
    rows = table(inp)
    rank = next(i for i, r in enumerate(rows, 1) if r["state"] == home)
    others = [r["monthly"] for r in rows if r["state"] != home]
    return dict(rows=rows, rank=rank, n=len(rows),
                median_others=statistics.median(others) if others else None,
                home=next(r["monthly"] for r in rows if r["state"] == home))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--payor", type=float, required=True, help="payor gross annual")
    ap.add_argument("--recip", type=float, required=True, help="recipient gross annual")
    ap.add_argument("--nights", type=int, default=182, help="payor overnights of 365")
    ap.add_argument("--kids", type=int, nargs="+", default=[5, 8, 14], help="children's ages")
    ap.add_argument("--payor-premium", type=float, default=0.0, help="weekly")
    ap.add_argument("--recip-premium", type=float, default=0.0, help="weekly")
    ap.add_argument("--childcare", type=float, default=0.0, help="weekly work-related child care the recipient pays")
    a = ap.parse_args()
    inp = states.Inputs(a.payor, a.recip, tuple(a.kids), a.nights, a.payor_premium, a.recip_premium,
                        childcare_wk=a.childcare)
    if a.childcare:
        skip = [n for n, m in states.modules().items() if "childcare_wk" not in open(m.__file__).read()]
        if skip:
            print(f"NOTE: these modules ignore child care: {', '.join(sorted(skip))}\n")
    s = summary(inp)
    for i, r in enumerate(s["rows"], 1):
        print(f"{i:3} {r['state']:22} ${r['monthly']:>9,.2f}/mo  ${r['monthly'] * 12 / 52:>8,.2f}/wk  {r['flag']}")
    print(f"\nMassachusetts: rank {s['rank']} of {s['n']}, ${s['home'] * 12 / 52:,.2f}/wk")
    if s["median_others"] is not None:
        print(f"Median of the other {s['n'] - 1}: ${s['median_others'] * 12 / 52:,.2f}/wk")


if __name__ == "__main__":
    main()
