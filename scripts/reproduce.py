"""Recompute the numerical tables offline and optionally compare the saved CSVs."""
import argparse
import csv
import io
import json
from collections import defaultdict
from itertools import product
from pathlib import Path

from contrasts import contrasts
from check import ROOT, check, compute, data

DAYS = ("monday", "tuesday", "wednesday")


def number(x):
    """All nonintegral values here have exact short decimal representations."""
    return format(x, ".12g") if isinstance(x, float) else x


def encode(rows):
    fields = tuple(rows[0])
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        check(tuple(row) == fields, "inconsistent CSV fields")
        writer.writerow({k: number(v) for k, v in row.items()})
    return stream.getvalue().encode("utf-8")


def edgewater(tables, result):
    ex, counts = result["example"], result["ohio"]
    now, old = (counts[ex["period"] + "_" + name] for name in ("Nowcast", "Persistence"))
    n, high = now["n"], now["pos"]
    low = n - high

    def metric(rule, name, value, unit="mornings", base=None, scope="figure_2",
               basis="derived"):
        tables["edgewater_metrics"].append(dict(
            scope=scope, basis=basis, rule=rule, metric=name,
            value=value, unit=unit, denominator_mornings=base))

    for row in data("ohio.csv"):
        rule = row["rule"]
        d = counts[ex["period"] + "_" + rule]
        for name, base in (("n", None), ("positive", n), ("correct_pct", n),
                           ("sensitivity_pct", high), ("specificity_pct", low)):
            metric(rule, name, row[name], "percent" if name.endswith("_pct") else "mornings",
                   base, basis="reported_aggregate")
        for name, base in (("TP", high), ("TN", low), ("FP", low), ("FN", high), ("correct", n)):
            metric(rule, name, d[name], base=base)
        metric(rule, "high_calls", d["TP"] + d["FP"], base=n, scope="additional_check")
    for name, base in (("shared_misses", high), ("unique_old_hits", high),
                       ("more_correct", n), ("fewer_false_alarms", low), ("fewer_detections", high)):
        metric("comparison", name, ex[name], base=base, scope="figure_2" if
               name in ("shared_misses", "unique_old_hits", "more_correct") else "additional_check")
    for group in ex["exceedance_groups"]:
        checked = group["checked_on_disagreement"]
        tables["edgewater_exceedances"].append(dict(
            scope="figure_2", basis="derived", nowcast_high=group["nowcast"],
            persistence_high=group["previous"], mornings=group["mornings"],
            hypothetical_checked=checked, hypothetical_skipped=group["mornings"] - checked))

    # All low-day overlap counts compatible with the two sets of margins.
    lower = max(0, now["FP"] + old["FP"] - low)
    upper = min(now["FP"], old["FP"])
    check([row[0] for row in ex["compatible_overlaps"]] == list(range(lower, upper + 1)),
          "false alarm overlap range")
    for k, added, withdrawn, different in ex["compatible_overlaps"]:
        only_now, only_old = now["FP"] - k, old["FP"] - k
        neither = low - k - only_now - only_old
        check(only_now == added and only_old + old["TP"] == withdrawn, "disagreements")
        check(only_old - only_now - old["TP"] == ex["more_correct"], "margin on disagreements")
        check(only_old - only_now == ex["fewer_false_alarms"], "false alarm margin")
        tables["edgewater_overlap"].append(dict(
            scope="additional_check", basis="compatible_aggregate",
            shared_false_alarms=k, nowcast_only_false_alarms=only_now,
            persistence_only_false_alarms=only_old, shared_true_negatives=neither,
            nowcast_only_high=added, persistence_only_high=withdrawn,
            all_disagreements=different, agreement_mornings=n - different,
            correct_margin_on_disagreements=only_old - only_now - old["TP"]))



def trial(tables, rules):
    """Enumerate binary histories. Inputs always predate the forecast they inform."""
    days=rules['days']
    initial=tuple(rules['last_before_trial'])
    weather=rules['weather']
    target=days.index(rules['activity_day'])
    check(target==1 and weather==[0,0,0] and initial==('Sunday',1),'fixed illustration')
    def trace(y,mask,archive):
        src,old=initial
        reports=[]; prior=[]; sources=[]; missed=[]
        for i,(v,keep) in enumerate(zip(y,mask)):
            prior.append(old)
            sources.append(src)
            missed.append(int(v==1 and weather[i]==old==0))
            reports.append(v if keep else '')
            if keep or archive:
                old=v
                src=days[i]
        return reports,prior,sources,missed
    def recover(y,mask,archive):
        obs=trace(y,mask,archive)
        fits=[trace(other,mask,archive) for other in product((0,1),repeat=3)
              if trace(other,mask,archive)[:3]==obs[:3]]
        return obs,fits
    def decide(flags):
        return 'Unresolved' if len(flags)>1 else ('Daily' if 1 in flags else 'Two tests')
    for name,mask in rules['plans'].items():
        check(sum(mask)==2 and mask[0]==1,'budget and Monday')
        for scenario,y in rules['examples'].items():
            for mode in ['replay','archive']:
                if mode=='archive' and name!='MW':continue
                (retained,cf,sources,miss),fits=recover(y,mask,mode=='archive')
                for i,day in enumerate(days):
                    tables['trial_forecasts'].append(dict(scenario=scenario,plan=name,method=mode,day=day,
                     full_high=y[i],retained_high=retained[i],weather_high=weather[i],
                     carried_high=cf[i],source=sources[i],shared_miss=miss[i],group_swim=int(i==target)))
                states={f[3][target] for f in fits}
                tables['trial_decisions'].append(dict(scenario=scenario,plan=name,method=mode,
                    full=decide({miss[target]}),retained=decide(states),
                    possible_no_miss=int(0 in states),possible_miss=int(1 in states),
                    wednesday_source=sources[2],wednesday_forecast=cf[2]))
        for y in product((0,1),repeat=3):
            (_,_,_,miss),fits=recover(y,mask,False)
            for scope in ['Tuesday','Any day']:
                def criterion(x):
                    return x[target] if scope=='Tuesday' else int(any(x))
                states={criterion(f[3]) for f in fits}
                tables['trial_checks'].append(dict(plan=name,rule=scope,monday=y[0],tuesday=y[1],wednesday=y[2],
                       full=decide({criterion(miss)}),retained=decide(states)))
    check(len(tables['trial_checks'])==32,'verification rows')


def reservoir(tables, trial):
    """Whether the final qualifying day is in hand when crews are assigned."""
    days = trial['days']
    flags = trial['criterion_met']
    k = trial['consecutive_days']
    check(k == 3 and days == ['Monday','Tuesday','Wednesday','Thursday'], 'timeline')
    check(flags == [0,1,1,1] and trial['no_earlier_onset'], 'illustrated run')
    check(not trial['forecast_onset'], 'Monday forecast')
    check(trial['staffing_deadline'] == 'Friday morning', 'deadline')
    for plan, mask in trial['available_at_deadline'].items():
        check(len(mask)==len(days) and mask[:3]==[1,1,1], 'arrival mask')
        target = tuple(x if seen else '' for x,seen in zip(flags,mask))
        possible = [w for w in product((0,1), repeat=len(days))
                    if all(v=='' or v==x for v,x in zip(target,w))]
        statuses = {int(all(w[-k:]) and not w[0]) for w in possible}
        full = int(all(flags[-k:]) and not flags[0])
        known = 'Confirmed' if statuses=={1} else ('Excluded' if statuses=={0} else 'Unresolved')
        check(known == {'early':'Confirmed','late':'Unresolved'}[plan], 'staffing')
        tables['reservoir_decisions'].append(dict(
            delivery=plan, monday=target[0],tuesday=target[1],wednesday=target[2],
            thursday=target[3],full_record_tuesday_onset=full,
            possible_onset=int(1 in statuses),possible_no_onset=int(0 in statuses),
            monday_forecast_onset=int(trial['forecast_onset']),decision_time=trial['staffing_deadline'],
            tuesday_onset_by_deadline=known))
    # A separate comparison of observation schedules, with no forecast assumptions.
    for name, pattern in trial['patterns'].items():
        n = len(pattern)
        check(2*sum(pattern)==n, 'equal coverage')
        for start in range(n):
            seen = [pattern[(start+i)%n] for i in range(k)]
            tables['profile_schedules'].append(dict(
                plan=name,phase=start,phases=n,day_1=seen[0],day_2=seen[1],day_3=seen[2],
                profiles=sum(seen),all_three=int(all(seen)),none=int(not any(seen))))
        rows=[r for r in tables['profile_schedules'] if r['plan']==name]
        check(all(2*sum(r['day_'+str(i)] for r in rows)==n for i in (1,2,3)), 'daily inclusion')
        for col in ['all_three','none']:
            check(sum(r[col] for r in rows)=={'alternate':0,'cluster':1}[name], col)


def regenerate():
    tables=defaultdict(list)
    edgewater(tables,compute())
    trial(tables,json.loads((ROOT/'data/trial.json').read_text()))
    reservoir(tables,json.loads((ROOT/'data/reservoir.json').read_text()))
    contrasts(tables)
    return {name+'.csv':encode(rows) for name,rows in sorted(tables.items())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="write tables into a new directory")
    parser.add_argument("--verify", action="store_true",
                        help="compare calculated CSVs with the distributed tables (default without --out)")
    args = parser.parse_args()
    if args.out is not None and args.out.exists():
        parser.error("--out must name a new directory")
    outputs = regenerate()
    if args.verify or args.out is None:
        originals = {x.name for x in (ROOT / "tables").glob("*.csv")}
        if set(outputs) != originals:
            parser.error("table inventory differs from the supplied tables")
        for filename, content in outputs.items():
            supplied = ROOT / "tables" / filename
            if not supplied.is_file() or supplied.read_bytes().replace(b"\r\n", b"\n") != content:
                parser.error("missing or inconsistent reference table: " + filename)
        print(f"Verified {len(outputs)} reference tables.")
    if args.out is not None:
        args.out.mkdir(parents=True, exist_ok=False)
        for filename, content in outputs.items():
            with (args.out / filename).open("xb") as f:
                f.write(content)
        print(f"Wrote {len(outputs)} CSV files in {args.out}.")


if __name__ == "__main__":
    main()
