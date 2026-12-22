"""Recover the Edgewater counts with standard Python."""
from csv import DictReader
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(x, msg):
    if not x:
        raise ValueError(msg)


def data(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as source:
        return list(DictReader(source))


def pct(count, base):
    return (100*Decimal(count)/base).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def ohio_counts():
    """Find all integer cells consistent with the two marginal summaries."""
    ohio = {}
    for row in data("ohio.csv"):
        key = "_".join(row[k] for k in ("beach", "period", "rule"))
        check(key not in ohio, key + " duplicate")
        n, p = int(row["n"]), int(row["positive"])
        check((n, p) == (31, 10), "Edgewater mornings")
        candidates = [(tp, tn) for tp in range(p + 1) for tn in range(n - p + 1)
                      if pct(tp+tn, n) == Decimal(row["correct_pct"])
                      and pct(tp, p) == Decimal(row["sensitivity_pct"])]
        check(len(candidates) == 1, key + " integer cells")
        tp, tn = candidates[0]
        check(pct(tn, n-p) == Decimal(row["specificity_pct"]), key + " specificity")
        ohio[key] = dict(n=n, pos=p, TP=tp, TN=tn, FP=n-p-tn, FN=p-tp, correct=tp+tn,
                         accuracy=row["correct_pct"])
    check(set(ohio) == {"Edgewater_2a_Nowcast", "Edgewater_2a_Persistence"}, "source rows")
    return ohio


def edgewater(ex, ohio):
    check(ex["period"] == "Edgewater_2a", "Edgewater period")
    new, old = [ohio[ex["period"] + "_" + key] for key in ("Nowcast", "Persistence")]
    check(all((r["n"], r["pos"]) == (31, 10) for r in (new, old)), "Edgewater sample")
    check([(r["correct"], r["FP"], r["FN"]) for r in (new, old)]
          == [(19, 2, 10), (14, 9, 8)], "Edgewater classification counts")
    # With zero nowcast hits, the exceedance overlap follows from the two margins.
    # On low days the false-alarm overlap remains unknown.
    check(new["TP"] == 0 and old["TP"] == 2 and old["FN"] == 8, "shared misses")
    groups = [
        dict(nowcast=0, previous=0, mornings=old["FN"]),
        dict(nowcast=0, previous=1, mornings=old["TP"])
    ]
    for group in groups:
        group["checked_on_disagreement"] = (
            group["mornings"] if group["nowcast"] != group["previous"] else 0
        )
    check([g["checked_on_disagreement"] for g in groups] == [0, 2], "direct checks")
    ex.update(exceedance_groups=groups, fewer_false_alarms=old["FP"]-new["FP"],
              fewer_detections=old["TP"]-new["TP"], more_correct=new["correct"]-old["correct"])
    check((ex["fewer_false_alarms"], ex["fewer_detections"], ex["more_correct"]) == (7, 2, 5),
          "changes in counts")
    joint = []
    for common in range(min(new["FP"], old["FP"]) + 1):
        low = new["n"] - new["pos"]
        check(low - new["FP"] - old["FP"] + common >= 0, "joint counts")
        add = new["FP"] - common
        withdraw = old["FP"] - common + old["TP"]
        joint.append([common, add, withdraw, add + withdraw])
    check(joint == [[0, 2, 11, 13], [1, 1, 10, 11], [2, 0, 9, 9]], "possible overlaps")

    ex.update(compatible_overlaps=joint, shared_misses=old["FN"], unique_old_hits=old["TP"])


def compute():
    ohio=ohio_counts()
    ex=dict(period="Edgewater_2a")
    edgewater(ex,ohio)
    return dict(ohio=ohio,example=ex)
