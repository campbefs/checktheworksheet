"""Massachusetts: a wrapper over model/worksheet.py, which is checked against the official CJ-D 304 scripts.

Massachusetts counts no overnights; the Worksheet chooses a box. Equal time (payor 175+ overnights) is
Box 1 (shared); anything less is Box 2 (recipient has primary residence). 2025 Guidelines § II.D.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import worksheet  # noqa: E402

STATE = "Massachusetts"
SOURCES = ["data/extracted/Guidelines.flow.txt (2025 Guidelines § II.D, Table A, Table B)",
           "data/extracted/cjd304-xfa.xml (CJ-D 304 field scripts)"]


def monthly(inp):
    box = 1 if inp.payor_overnights >= 175 else 2
    kids = sum(1 for a in inp.ages if a < 18)
    r = worksheet.run(box, inp.recip_annual / 52, inp.payor_annual / 52, kids,
                      a_health=inp.recip_premium_wk, b_health=inp.payor_premium_wk,
                      a_childcare=(inp.childcare_wk,) if inp.childcare_wk else ())
    return r["7d"] * 52 / 12
