"""Figure 5: the fifty-one jurisdictions at one set of incomes. (a)/(b) monthly orders S1/S2, MA highlighted,
tier-50 rows (Georgia held out). (c) tile map: formula credit at 122 overnights, 28 yes / 23 no."""
import json
import os
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from _common import ROOT, write_csv, out, theme, facts

theme.apply("light"); P = theme.P
D = os.path.join(ROOT, "data", "fifty-state")
ABBR = {"Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO",
        "Connecticut": "CT", "Delaware": "DE", "District of Columbia": "DC", "Florida": "FL", "Georgia": "GA", "Hawaii": "HI",
        "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA",
        "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
        "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ",
        "New Mexico": "NM", "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
        "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
        "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
        "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY"}
TILES = {"AK": (0, 0), "ME": (0, 10), "VT": (1, 9), "NH": (1, 10),
         "WA": (2, 0), "ID": (2, 1), "MT": (2, 2), "ND": (2, 3), "MN": (2, 4), "IL": (2, 5), "WI": (2, 6), "MI": (2, 7), "NY": (2, 8), "MA": (2, 9), "RI": (2, 10),
         "OR": (3, 0), "NV": (3, 1), "WY": (3, 2), "SD": (3, 3), "IA": (3, 4), "IN": (3, 5), "OH": (3, 6), "PA": (3, 7), "NJ": (3, 8), "CT": (3, 9),
         "CA": (4, 0), "UT": (4, 1), "CO": (4, 2), "NE": (4, 3), "MO": (4, 4), "KY": (4, 5), "WV": (4, 6), "VA": (4, 7), "MD": (4, 8), "DE": (4, 9),
         "AZ": (5, 1), "NM": (5, 2), "KS": (5, 3), "AR": (5, 4), "TN": (5, 5), "NC": (5, 6), "SC": (5, 7), "DC": (5, 8),
         "OK": (6, 3), "LA": (6, 4), "MS": (6, 5), "AL": (6, 6), "GA": (6, 7),
         "HI": (7, 0), "TX": (7, 3), "FL": (7, 7)}
assert len(TILES) == 51 and set(TILES) == set(ABBR.values())


def strip(rows, key, title, name, custody, xmax=None, subtitle="Monthly order at one set of incomes.", notes_extra=""):
    rows = sorted(rows, key=lambda r: r[key])
    fig, ax = theme.figure(9, 10)
    fig.subplots_adjust(bottom=0.05, top=0.90)
    y = range(len(rows))
    colors = [P["series"][1] if r["state"] == "Massachusetts" else P["series"][0] for r in rows]
    ax.barh(list(y), [r[key] for r in rows], color=colors, height=0.62)
    ax.set_yticks(list(y)); ax.set_yticklabels([r["state"] for r in rows], fontsize=8.5)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
    ax.set_ylim(-0.6, len(rows) - 0.4)
    if xmax:
        ax.set_xlim(0, xmax)
    ax.grid(axis="y", visible=False)
    theme.finish(ax, title=title,
                 subtitle=subtitle,
                 comma=False,
                 pairs=facts(custody, 3, "None (base support)", "\\$201,000 / \\$29,640"),
                 notes="Each state's amount comes from its own guidelines, computed by a module checked against that state's official calculator or worksheet. Own premiums "
                       "(\\$43/\\$33) as each state treats them. One set of incomes only." + notes_extra,
                 source="data/fifty-state/engine-51-2026-11-29.json")
    theme.save(fig, out(name))


def top_ten(tier, name):
    """Home-page hero version of the equal-time ranking, added 2026-09-26: the full fifty-row strip
    is unreadable at hero width on a phone. The ten highest states plus the median of every other
    state, large type, a dollar label on every bar."""
    import statistics
    rows = sorted(tier, key=lambda r: -r["s1"])
    others = [r["s1"] for r in rows if r["state"] != "Massachusetts"]
    med = statistics.median(others)
    shown = rows[:10][::-1]
    labels = ["Median, all other states"] + [r["state"] for r in shown]
    vals = [med] + [r["s1"] for r in shown]
    colors = [P["div_mid"]] + [P["series"][1] if r["state"] == "Massachusetts" else P["series"][0] for r in shown]
    fig, ax = theme.figure(9, 6.4)
    y = list(range(len(vals)))
    ax.barh(y, vals, color=colors, height=0.66)
    ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=13)
    for t in ax.get_yticklabels():
        if t.get_text() == "Massachusetts":
            t.set_fontweight("bold")
    for yi, v in zip(y, vals):
        ax.text(v + 40, yi, f"${v:,.0f}", va="center", fontsize=12, color=P["text"])
    ax.set_xlim(0, max(vals) * 1.16)
    ax.set_ylim(-0.6, len(vals) - 0.4)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
    ax.grid(axis="y", visible=False)
    theme.finish(ax, title="At equal parenting time, Massachusetts orders the most of the fifty states",
                 subtitle="Monthly order, the same family in every state. The ten highest, and the median of the rest.",
                 comma=False,
                 pairs=facts(1, 3, "None (base support)", "\\$201,000 / \\$29,640"),
                 notes="Each state's amount comes from its own guidelines, computed by a module checked against that state's official calculator or worksheet. "
                       "One set of incomes only; the full ranking is E11.",
                 source="data/fifty-state/engine-51-2026-11-29.json")
    theme.save(fig, out(name))


def main():
    tier = json.load(open(os.path.join(D, "engine-51-2026-11-29.json")))  # 2026-11-29: the engine
    ma = next(r for r in tier if r["state"] == "Massachusetts")
    top_ten(tier, "fig5d_states_S1_top10.png")
    # Shared with fig10_ma_shared_vs_primary.py (E17): same formula, so the lead pair E12/E17
    # renders at an identical x-axis range. Do not change one without the other.
    pair_xmax = max(max(r["s2"] for r in tier), ma["s1"]) * 1.08
    strip(tier, "s1", "At equal parenting time, Massachusetts orders the most of the fifty states", "fig5a_states_S1.png", 1)
    strip(tier, "s2", "With the lower earner primary, only Hawaii orders more than Massachusetts", "fig5b_states_S2.png", 2, xmax=pair_xmax,
          notes_extra=" Same states, axis, and colors as E17, so the two read as a pair.")
    write_csv("fig5_states.csv", ["state", "s1", "s2"], [(r["state"], r["s1"], r["s2"]) for r in tier])

    cr = json.load(open(os.path.join(D, "credit-at-122-2026-09-05.json")))
    fig, ax = theme.figure(11, 7.4)
    for r in cr["rows"]:
        ab = ABBR[r["state"]]; row, col = TILES[ab]
        yes = r["credit_at_122"] == "Y"
        face = P["series"][0] if yes else P["div_mid"]
        ax.add_patch(Rectangle((col, -row), 0.94, 0.94, facecolor=face, edgecolor=P["surface"], lw=2))
        ax.text(col + 0.47, -row + 0.47, ab, ha="center", va="center", fontsize=10, weight="bold" if ab == "MA" else "normal",
                color=P["surface"] if yes else P["text"])
    ax.set_xlim(-0.2, 11.2); ax.set_ylim(-7.3, 1.2); ax.set_aspect("equal"); ax.axis("off")
    t = cr["tally"]
    theme.finish(ax, title=f"In Massachusetts and {t['N'] - 1} other states, having the children a third of the time lowers the order by nothing",
                 subtitle="Blue: a formula credit at 122 overnights a year. Grey: none.",
                 pairs=[("Counted", "Any formula credit at 122 overnights"), ("Children", "3"),
                        ("Child care", "None"), ("Incomes", "\\$201,000 / \\$29,640")],
                 notes="A count, not a dollar amount. Massachusetts's Box 2 already assumes a parent has the children "
                       "about a third of the time, without a discrete credit for it.",
                 source="data/fifty-state/credit-at-122-2026-09-05.json")
    theme.save(fig, out("fig5c_credit_at_122_tilemap.png"))
    print("fig5 written")


if __name__ == "__main__":
    main()
