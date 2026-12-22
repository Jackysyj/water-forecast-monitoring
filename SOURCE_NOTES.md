# Sources, assumptions and reproducibility

The [source register](SOURCES.csv) follows the order in the manuscript. References 1, 9 and 15 were used at abstract level only. The six settings in Fig. 1 form a hypothetical catchment. Fig. 2 rests on published aggregate counts. The beach sampling schedules, group swim and all management decisions in Fig. 3 are hypothetical. The Beaverdam study supplied a scientific criterion and an example of updating a model less often than observations were collected. It did not set a staffing rule.

## Prediction and the cost of monitoring

**1.** [Grey et al., abstract](https://doi.org/10.1016/j.jhydrol.2025.134868) compare spatial network designs for predicting stream temperatures. The reported 66-site subset performed comparably to the 89-site network for this purpose. This is a modelling comparison. We do not infer that any stations closed or that the two designs preserved detection of management-relevant events.

**2.** The [US Environmental Protection Agency beach guidance, section 4.3.2.1.2, printed p. 52](https://www.epa.gov/sites/default/files/2018-12/documents/national-beach-guidance-2014-report.pdf#page=61) gives a conditional example of moving from twice-weekly to weekly monitoring while staying within the locally chosen limit on forecast errors. Asking how the remaining observations would reveal a need to restore testing is the proposal examined here.

**3.** [Zaniolo, Giuliani and Herman, sections 5.1 and 5.2](https://doi.org/10.1029/2025WR042745) discuss selecting observations to serve management objectives. See in particular the discussion preceding Fig. 4 in the publisher’s full text. The manuscript applies that premise to a cut that can alter both a later forecast and the evidence available for acting on an error.

**4.** [Alazaiza et al., section 8, p. 10 and Table 4](https://doi.org/10.1016/j.dwt.2026.102022) discuss forecast-guided sampling and retaining scheduled or probability-based reference observations.

## Figure 2. Lake Erie, Edgewater beach

**5.** Francy, Bertke and Darner report the results used in Fig. 2 in [US Geological Survey Open-File Report 2009–1066, printed p. 8, Table 2](https://pubs.usgs.gov/of/2009/1066/pdf/ofr20091066.pdf#page=14). The [two input rows](data/ohio.csv) cover Edgewater beach, subseason 2a, 18 June to 18 July 2008. See [printed pp. 3–7](https://pubs.usgs.gov/of/2009/1066/pdf/ofr20091066.pdf#page=9) for the models, sampling, changes to the Nowcast and the information used for advisories. Performance in this period cannot be extrapolated to the whole season. No individual warning history or change in exposure is inferred.

Each row covers 31 mornings, ten with more than 235 *E. coli* colony-forming units per 100 ml. For the Ohio Nowcast and persistence, respectively, the percentages correct were 61.3% and 45.2%, sensitivities 0% and 20%, and specificities 90.5% and 57.1%. Only one integer count in each cell is compatible with these figures at the reported precision.

| Rule | Exceedances detected | Correct calls within the standard | False alarms | Misses | Total correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ohio Nowcast | 0 | 19 | 2 | 10 | 19 |
| Previous day | 2 | 12 | 9 | 8 | 14 |

Because the Nowcast missed all ten exceedances, the eight misses by the previous-day rule were shared. The other two were the only disagreements on high mornings. The aggregate record leaves the dates unknown. The [possible overlaps of false alarms](tables/edgewater_overlap.csv) allow 9, 11 or 13 disagreements across all 31 mornings. The Nowcast had five more correct calls in every case.

**6.** [Sawade, Landwehr and Scheffer, pp. 5–6](https://proceedings.neurips.cc/paper/2012/file/92fb0c6d1758261f10d052e6e2c1123c-Paper.pdf#page=5) discuss selecting disagreements under a simplifying approximation for binary predictions with zero–one loss. For paired classifications, agreement contributes equally to the two totals. Fig. 2c illustrates consulting archived laboratory reports directly only on mornings with different forecasts. This would retrieve two of the ten high results and skip the eight shared misses. All samples had already been taken. A previous-day prediction can itself disclose the preceding result.

## What changes if a visit is removed

**7.** The [Wisconsin Department of Natural Resources, 2014 beach season summary, PDF pp. 4 and 7–8](https://www.wistatedocuments.org/digital/api/collection/p267601coll4/id/10363/download#page=7) describes ten beaches using field and online data on sampling days and online data alone on other days. Keeping a parallel online-only forecast on a verification visit is an illustration here.

**8.** [Santos and Zanchi, Results, comparison on a common sample, Table 4 and Discussion](https://doi.org/10.1007/s12145-026-02298-1) examine sparser schedules drawn from existing Buranhém River surveys. They estimate the conditional probability of detecting at least one recorded exceedance. This comparison depends on the sampled record. It cannot identify unobserved events between surveys or prescribe a weekly schedule for a beach.

**9.** [Leecaster and Weisberg, abstract only](https://doi.org/10.1016/S0025-326X(01)00130-8) simulate changes in sampling frequency with repeat sampling after high counts.

**10.** [Brasseale et al., p. 14679, Daily Beach Advisories](https://pmc.ncbi.nlm.nih.gov/articles/PMC10552543/) compare advisory rules under simulated sampling schedules.

**11.** [Hu et al., sections 2.1 and 3.2.1](https://doi.org/10.1002/qj.4933) discuss assessing the value of observations by withholding them and rerunning forecasts.

**12.** [Richards et al., PDF p. 6 and p. 8, Table 1 (continued), item 3a.v](https://doi.org/10.1038/s44221-023-00069-6) discuss audit trails and auditing operational records for models in use.

**13.** [Jiang et al., p. 4 and Fig. 3](https://doi.org/10.1038/s41545-026-00610-6) address parallel trials and inputs available at decision time.

**14.** [Alsiyami and Al-Eidarous, sections 4.4 and 5.4, Appendices B.1 and C.2, and Discussion](https://doi.org/10.3390/computers15120947) distinguish evidence available to an evaluator from evidence a controller can use to resume an AI service. In the fixed replay, the controller lacks access to the complete evaluation record. The adaptive experiment also allows observed labels to affect subsequent model selection.

## Figure 3a,b. Two possible weeks at a beach

**15.** [Manski, abstract only](https://doi.org/10.1016/j.ijar.2004.10.006) discusses limits on what incomplete records can establish. The possible histories below follow from the stated trial assumptions.

The [trial](data/trial.json) is a logical example. Daily samples are collected for verification. Proposed schedules keep Monday and Wednesday (MW) or Monday and Tuesday (MT). The cost per extra test is assumed equal. Neither mandatory monitoring nor protective action is withdrawn. The trial assumes those actions do not change subsequent water conditions. No other information available by noon on Thursday identifies the missing count.

A group swim is scheduled in advance for Tuesday. It changes the consequence of a miss, not the assumed probability of contamination. Both forecasts calling the water acceptable when the Tuesday count exceeds the standard would require testing all three mornings of the following week. Otherwise the rule allows two tests. This illustrative choice concerns discretionary sampling only. The full record is used for checking the forecasts made with the reduced inputs. It never supplies a dropped input in a valid replay.

Sunday's count was high. Each test result arrives after that day's forecasts and before the next morning's forecasts. The weather model predicts acceptable counts on all three days. The second forecast carries forward the most recent retained result. The paired histories in panel a have identical weather and low counts on Monday and Wednesday. The Tuesday value is either high or low. The [forecast table](tables/trial_forecasts.csv) gives the available measurements, sources and forecasts. In panel b the incorrect archive approach hides Tuesday's report but preserves its use in Wednesday's forecast. This makes the Monday and Wednesday plan appear capable of recovering the right decision in both histories.

The [decision table](tables/trial_decisions.csv) compares each history with every binary history consistent with the retained results, both forecasts and source days. If the same remaining evidence supports opposite decisions, the entry is Unresolved. This is an evidential result, not a third testing schedule. The [logic checks](tables/trial_checks.csv) cover all eight three-day sequences for both schedules, under the swim-day criterion and the stricter any-day alternative. If a shared miss on any day counts, the all-low sequence is indistinguishable from a high on the unobserved day for either plan. These are exhaustive tests of a stated rule. The rows do not imply equal probabilities or estimate field frequencies.

## Figure 3c. What reaches the reservoir operator in time

**16.** Wander et al., [Ecosphere article and figures](https://vtechworks.lib.vt.edu/bitstreams/2101eefb-566d-41ba-bc8f-10654ea00a0d/download#page=9), [publisher record](https://doi.org/10.1002/ecs2.4752).

- **Site and measurements, pp. 4–5 and Fig. 1.** Beaverdam Reservoir is a secondary drinking water supply in Virginia. Temperatures measured every ten minutes were processed into daily means.
- **Forecast experiments, pp. 7–9. Results, p. 10 and Fig. 6 on p. 13.** Daily forecasts for 2021 were checked against the same sensor record even when the model was updated with observed temperatures only every seven days. Across depths and the year, daily updating gave the lowest root mean square error at lead times of 1–7 days and weekly updating at 8–35 days. Rankings can differ by season and depth.
- **Analysis for question 2, p. 9.** Stratification onset was dated to the first of at least three consecutive days when the density difference between near-surface water and the deepest observation that day reached at least 0.1 kg m⁻³. The Methods use an inclusive threshold and the caption to Fig. 3 uses a strict inequality. Confirming a run beginning on Tuesday requires observations through Thursday. This timing argument is independent of equality at the threshold.

The study used the density criterion to distinguish stratified from mixed periods. The operator’s Monday update, response to a missed onset, Friday staffing decision and choice between two delivery times are hypothetical. In both versions the measurements are available before the next model update. Neither arrangement is presented as an operating policy or measured saving.

The [scenario file](data/reservoir.json) has condition flags, not field temperatures or measured densities. The forecast made on Monday leaves out the onset. No earlier onset has occurred that season. Monday is below the criterion. The near-surface and deep measurements for Tuesday to Thursday satisfy it on every day. The [timing comparison](tables/reservoir_decisions.csv) withholds the Thursday pair from the late delivery until after Friday morning’s assignment. The remaining evidence is also consistent with a day below the criterion on Thursday. Removing Wednesday’s deep observation illustrates a possible break in the record. The text also varies the availability of Thursday’s surface reading while holding its deep reading fixed. These are separate checks of what information a pair provides. Neither changes the input flags plotted in Fig. 3c.

In the separate [schedule check](tables/profile_schedules.csv), a phase is drawn once, uniformly from the positions in a repeated schedule. Over any fixed three-day window each calendar day is covered with probability one half. Alternating days give zero probability of observing all three and zero probability of observing none. A three-on, three-off pattern gives one sixth for each. These are coverage probabilities conditional on a hypothetical schedule. Verifying a specified run is different from identifying the first run of a season, which needs earlier information too.

## Implications for monitoring networks

**17.** [US Geological Survey memorandum SW2016.07 / WQ2016.10, Attachment A, items 4–5](https://water.usgs.gov/water-resources/memos/memo.php?id=467). Validation sampling continues after fitting. In one branch of the guidance, two consecutive residuals of roughly two to three standard errors on the same side prompt checks for equipment problems and watershed anomalies. When neither explains the discrepancy, a further validation sample is called for at the next visit or within 30 days. This describes contemporaneous sediment estimation. It is a precedent for checking a model and responding to errors, not a forecast or a rule for the beach or reservoir.

**18.** [Haasnoot et al., pp. 275–276 and Fig. 2](https://doi.org/10.1016/j.gloenvcha.2018.08.003) consider the time needed to act on a signal.

**19.** [Raso et al., section 2, Table 1 and equation 1b](https://www.mdpi.com/2071-1050/11/6/1716) examine the probability of a signal given a specified adaptation tipping point.

**20.** [Luhede et al., sections 2–3](https://doi.org/10.1016/j.ecolecon.2024.108128) relate the value of information in water quality monitoring to management choices and consequences.

## Figure 1. A hypothetical catchment

The [network description](data/catchment.json) specifies the six sites, their roles and the schematic supply and return paths. The locations are not a map of a real catchment. No transport, flow direction between wells, travel times or hydraulic connections between actual study sites are inferred. Locations, geometry and symbol sizes are schematic. The reservoir (1) and beach (6) use the hypothetical records examined in detail in Fig. 3, including the timing of the last pair of reservoir readings, and the contrasting Tuesdays under the Monday–Wednesday replay. The blue markers denote a value shared across the cases. In the reservoir example, identical readings can reach the operator at different times.

The four other settings draw on the following sources. The artificial readings, the comparison rules and all thresholds in the examples at sites 2–5 are specified in [contrasts.json](data/contrasts.json). No curves, clocks, concentration series, operational decisions or estimated savings are taken from these sources. Each site poses a separate question, and the cases at one site do not imply what happens at another.

**21.** [Goodling et al., Groundwater Gradients, text on daily means and on the pairs in Fig. 21B](https://doi.org/10.3133/sir20225054). The [official web version](https://pubs.usgs.gov/publication/sir20225054/full) describes daily mean water levels and vertical hydraulic gradients in nested wells. For site 2, yesterday’s deep head was higher. With today’s shallow mean head at 10.0 m, the deep mean of 9.9 or 10.1 m on the same datum changes the sign of deep minus shallow. This is a check on the ordering of two heads. It does not establish a regional flow direction.

**22.** [Robson et al., report SC130006/R, PDF p. 42, section 5.1.3](https://assets.publishing.service.gov.uk/media/60364fcad3bf7f0ab6856b6b/Understanding_the_performance_of_flood_forecasting_models_-_report.pdf#page=42). The operational illustration in the report times the interval from an instruction to issue a warning to exceedance of a gauge threshold. It distinguishes this from the time from a forecast origin to a predicted crossing. We use the report date on PDF p. 2. The later [project listing](https://www.gov.uk/flood-and-coastal-erosion-risk-management-research-reports/understanding-the-performance-of-flood-forecasting-models) has a separate web publication date. For site 3 we define the endpoint explicitly as first reaching 3 m. The series are piecewise linear between specified points. A simulated instruction at 06:00 precedes that endpoint by 1 h or 3 h. With a hypothetical target of at least 2 h, only the second case meets it. No actual public delivery or receipt is inferred.

**23.** [Guida et al.](https://doi.org/10.1016/j.scitotenv.2021.146834). The [publisher’s accessible sections](https://www.sciencedirect.com/science/article/abs/pii/S0048969721019045) on plant operation, diurnal and seasonal variability, and the discussion identify secondary effluent supplied to an ion exchange demonstration plant and describe variation in ammonium over a day. The source was checked in these sections and the text referring to Fig. 1a,d. The full paper and original figure were not independently evaluated. At site 4 the arithmetic means of 24 hourly readings, expressed as nitrogen, are both 1.0 mg N/L. The maxima are 3.2 and 1.0 mg N/L. Only the first exceeds our illustrative 2 mg N/L screening level. The comparison assumes the station still obtains all 24 readings. We do not model a flow-weighted composite, permit compliance or a downstream concentration.

**24.** [Greater Cincinnati Water Works, 24 February 2023](https://www.cincinnati-oh.gov/water/news/ohio-river-test-results-show-no-contaminants/). The utility describes sampling river water near the closed intake after a spill, including a sample on 19 February. This source establishes the sampling location and closure. No historical detection outcome is used. At site 5 the utility is assumed to switch to reserves. The two series differ on whether the target was detected in the river checks during a specified interval. A non-detection in the samples does not establish continuous absence or justify a reopening decision.

The [readings](tables/contrasts_readings.csv) and [results](tables/contrasts.csv) are generated with the standard library. Cases I and II have identical retained summaries within each pair but different answers to the question in that row. The final column gives 1 for yes and 0 for no. These answers do not rank the cases or assign probabilities. In the contrast tables, the field named panel is a data key. The keys a, b, c and d map to sites 2, 3, 4 and 5, respectively, within Fig. 1b. They do not denote the two main panels of Fig. 1.
