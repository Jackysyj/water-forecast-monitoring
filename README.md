# Freshwater observations and forecast checks

Supporting data and code for *The freshwater observations that forecasts cannot replace*.

**[Siyuan Jiang](https://orcid.org/0009-0003-9109-8882) and Ying Yang** · Lanzhou University · v1.0.0

The examples distinguish the observations needed to issue a forecast from those needed to detect an error in time to act. The Lake Erie results use published aggregate statistics. The catchment and the decisions in the beach and reservoir trials are hypothetical.

[Sources](SOURCES.csv) · [Evidence and assumptions](SOURCE_NOTES.md) · [Citation](CITATION.cff) · [Licences](LICENSES.md)

## Reproduction

Verify the ten tables offline with Python 3 using only its standard library.

```sh
python3 -B -S scripts/reproduce.py --verify --out rebuilt-tables
```

Install the versions in `requirements-figures.txt` in a separate environment and provide Arial regular and bold via `FIGURE_FONTS` if they are outside the default system locations. Fonts are not redistributed. Then draw three editable SVG and white-background 600 dpi PNG files from the supplied tables.

```sh
python3 -B scripts/figures.py --out rebuilt-figures --dpi 600
```

Use fresh output directories. Rendering may vary with font files or library versions.

## Inputs and outputs

- [Evidence and limitations](SOURCE_NOTES.md) and [source register](SOURCES.csv) give source pages, dates, links and reading scope.
- The [hypothetical catchment](data/catchment.json) places the reservoir and the beach alongside four other [contrasts](data/contrasts.json). Their [input series in long form](tables/contrasts_readings.csv) and [verification questions and answers](tables/contrasts.csv) support Fig. 1. No series in that figure is a field measurement. See [source notes](SOURCE_NOTES.md) for the distinction between cited monitoring practice and the examples. To draw just this figure, add `--only 1` to the drawing command.
- [Fig. 2. Published inputs](data/ohio.csv) are two aggregate rows for Edgewater, subseason 2a. The three edgewater tables give counts, outcome groups and the possible overlap of false alarms. Column positions in Fig. 2b,c do not imply dates. No daily alert sequence is reconstructed.
- [Fig. 3a,b. Hypothetical inputs](data/trial.json) supply the three-day example. A value of 1 is high, 0 is within the standard. A blank retained result means no test. The three trial tables distinguish what was measured from what could be known under a proposed schedule. MW retains Monday and Wednesday. MT retains Monday and Tuesday. The archive comparison is intentionally incorrect and is included as a diagnostic.
- [The decision table](tables/trial_decisions.csv) uses Daily for all three mornings next week, Two tests for a permissible cut and Unresolved when the evidence does not distinguish the two. The rule is specified before looking at the sequence. The any-day alternative in trial_checks.csv is a counterexample, not a second primary analysis.
- [Fig. 3c. Reservoir inputs](data/reservoir.json) represent a hypothetical three-day run, with no earlier onset. Values mark whether a condition holds, not physical measurements. The [two delivery times](tables/reservoir_decisions.csv) differ only in what is available by Friday morning. A blank denotes a missing daily result at that deadline. The [profile schedules](tables/profile_schedules.csv) give the two and six starting phases of the patterns compared in the text.
- [File checksums](CHECKSUMS.sha256) cover every other packaged file. All trial results are conditional arguments. The package contains no newly collected water measurements.

## Citation and reuse

Jiang, S. & Yang, Y. (2026). *Data and code for The freshwater observations that forecasts cannot replace* (v1.0.0). [Versioned release](https://github.com/Jackysyj/water-forecast-monitoring/releases/tag/v1.0.0).

Original data compilations, figures and documentation are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Scripts use the [MIT License](LICENSE). See [rights and reuse](LICENSES.md) for the scope of each licence.
