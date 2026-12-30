<div align="center">

<img src="assets/banner.svg" alt="StrataQuotaForge · Equal weights, unequal capacity" width="100%">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/StrataQuotaForge/actions/workflows/ci.yml)

</div>

**Allocate a fixed sample budget across strata with weights and capacity bounds, and diagnose infeasible plans before drawing items.**

[Interactive demo](#interactive-demo) · [Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

## One-minute demo

Request eight samples from strata containing 3 and 50 items. Equal weights call for four each. The smaller stratum tops out at 3, so the remaining 5 go to the larger one.

From the checkout with Python 3.11 or later

```bash
python strataquotaforge.py examples/weights.json --json
```

[Input](examples/weights.json) → [Full report](examples/weights.report.json) · `PASS` · exit `0`.

<details>
<summary>Inspect the JSON example</summary>

Input

```json
{"budget":8,"strata":[{"id":"rare","available":3},{"id":"common","available":50}],"target_weights":{"rare":1,"common":1}}
```

Reported `summary`

```json
{"budget":8,"allocated":8,"strata":2,"at_upper_bound":1}
```

</details>

<img src="assets/concept.svg" alt="The rare stratum can supply only 3 of a balanced target of 4. The common stratum receives the spare slot, making a 3–5 split." width="100%">

> Check the upper bound before interpreting the final ratio. Try changing the budget from 8 to 6 to make both quotas equal.

## Weights and hard bounds

Provide `target_weights` with one integer from 1 to 10⁹ per stratum ID. Omit it to allocate in proportion to inventory. Begin at each minimum, then assign the next slot to the eligible stratum with the largest `budget × weight − assigned × sum(weights)`. Equal deficits use the stratum ID in ascending order. A common multiplier leaves the result unchanged.

`details.quotas` gives `{"common":5,"rare":3}`. `at_upper_bound` counts strata at their maximum. Weights cannot override available stock or declared bounds. A budget outside the feasible interval still returns review. The tool allocates counts only.

## Interactive demo

Open [demo/index.html](demo/index.html) locally. The **Weights** example loads first.

Set the sample budget to 6. The rare and common strata now receive three places each.

<img src="assets/browser.png" alt="Distribute a fixed sample budget across bounded strata." width="100%">

[Watch the walkthrough](assets/walkthrough.mp4) · 13.5 seconds, silent with English captions.

## Why StrataQuotaForge?

- Minimum quotas exceed the budget.
- A rare stratum runs out.
- Naive rounding misses the target total.

## How it works

Allocate requested counts proportionally via deterministic largest-deficit selection under per-stratum minimum/maximum bounds. Return a concrete infeasibility witness rather than silently dropping a class.

## Quick start

You can also open [demo/index.html](demo/index.html), choose any of the three examples or edit the JSON, then select **Analyze**.

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python strataquotaforge.py examples/clean.json
python -m pip install .
strataquotaforge examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
strataquotaforge examples/flagged.json
```

<img src="assets/demo.svg" alt="StrataQuotaForge terminal runs, clean.json exits 0 and flagged.json exits 1" width="100%">

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from strataquotaforge import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["budget"] = 0
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "budget": 0,
  "minimum_feasible": 1,
  "maximum_feasible": 10
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
strataquotaforge examples/clean.json --json > report.json
```

## Input and output

strata: unique id, integer available, optional min and max; budget nonnegative integer <=100000. All counts are integers.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `budget` | `5` | `1` |
| `strata` | array (2) | array (2) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `budget` | `5` | `1` |
| `allocated` | `5` | — |
| `strata` | `2` | — |
| `minimum_feasible` | — | `2` |
| `maximum_feasible` | — | `6` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
strataquotaforge [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Generates quotas only; it does not choose specific data rows, nor guarantee geographic or group independence.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, standard library, v0.1.0, 0BSD" width="490">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
