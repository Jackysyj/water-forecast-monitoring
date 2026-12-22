"""Derive Figure 1 from paired, hypothetical records. No field data."""
from decimal import Decimal as D
import json
from check import ROOT, check


def contrasts(tables):
    example = json.loads((ROOT / 'data/contrasts.json').read_text(), parse_float=D)
    check(example['status'].startswith('Hypothetical'), 'source type')
    fixed = tables['contrasts']
    series = tables['contrasts_readings']

    def readings(panel, case, quantity, units, index, values):
        check(len(index) == len(values), 'number of readings')
        for pos, v in zip(index, values):
            series.append(dict(panel=panel, case=case, variable=quantity, unit=units, index=pos, value=v))

    def pair(panel, case, record, detail, question, answer):
        fixed.append(dict(panel=panel, case=case, retained=record, additional_evidence=detail,
                          verification_question=question, answer=int(answer)))

    a, b, c, d = [example[k] for k in 'abcd']
    start = a['previous_day']
    check(start['deep'] > start['shallow'], 'positive initial deep minus shallow head')
    for i, case in enumerate(('I', 'II')):
        h, z = a['shallow'], a['deep'][i]
        readings('a', case, 'daily_mean_head', 'm', ['shallow', 'deep'], [h, z])
        pair('a', case, f'shallow head {h} m', f'deep head {z} m',
             'Has deep minus shallow head changed from positive to negative?', z < h)

        levels = b['stage_records_m'][i]
        times = b['hours']
        readings('b', case, 'stage_by_hour', 'm', times, levels)
        check(times == list(range(6, 12)) and times[0] == b['instruction_hour'], 'clock hours')
        check(levels[0] < b['stage_m'], 'initial stage')
        peak = max(levels)
        first = next(hour for hour, v in zip(times, levels) if v >= b['stage_m'])
        lead = first - b['instruction_hour']
        pair('b', case, f"issue instruction {b['instruction_hour']:02}:00, peak {peak} m at "
             f"{times[levels.index(peak)]:02}:00", f'first reach {first:02}:00, lead {lead} h',
             f"Was lead shorter than {b['comparison_lead_hours']} h?", lead < b['comparison_lead_hours'])

        readings_c = c['hourly_mg_n_per_l'][i]
        check(c['hours'] == list(range(24)), 'one complete day')
        readings('c', case, 'ammonium_N_by_hour', 'mg N/L', c['hours'], readings_c)
        mean = sum(readings_c) / len(readings_c)
        high = max(readings_c)
        pair('c', case, f'arithmetic mean {mean:.1f} mg N/L', f'hourly maximum {high} mg N/L',
             f"Did any hourly reading exceed {c['screen_mg_n_per_l']} mg N/L?",
             high > c['screen_mg_n_per_l'])
        check(mean == D('1.0'), 'exact hourly mean')

        src, supply = d['river_beside_intake'][i], d['supply']
        check(set(src + supply) <= {0, 1} and not any(supply), 'detection flags')
        for label, observations in [('river', src), ('supply', supply)]:
            readings('d', case, label + '_by_check', 'detected', d['checks'], observations)
        pair('d', case, f'intake closed, {sum(supply)} of {len(supply)} supply checks positive',
             f'{sum(src)} of {len(src)} river checks positive',
             'Was the target detected in a river check by the closed intake?', any(src))

    for panel in 'abcd':
        left, right = [r for r in fixed if r['panel'] == panel]
        for key in ['retained', 'verification_question']:
            check(left[key] == right[key], (panel, key))
        check(left['additional_evidence'] != right['additional_evidence'], panel + ' distinction')
        check([left['answer'], right['answer']] == [1, 0], panel + ' answers')
