<div align="center">

<img src="assets/banner.svg" alt="StrataQuotaForge · Allocate an exact sample budget while respecting per-class bounds." width="100%">

**Allocate an exact sample budget while respecting per-class bounds.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/StrataQuotaForge/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

## Why StrataQuotaForge?

- Minimum quotas exceed the budget.
- A rare stratum runs out.
- Naive rounding misses the target total.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · budget" width="100%">

## Quick start

[Watch the walkthrough](assets/walkthrough.mp4) · 13.5 seconds, silent with English captions.

Open [demo/index.html](demo/index.html) locally in your browser. Select either fixture or edit the input.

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

<img src="assets/demo.svg" alt="StrataQuotaForge terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

Allocate requested counts proportionally via deterministic largest-deficit selection under per-stratum minimum/maximum bounds. Return a concrete infeasibility witness rather than silently dropping a class.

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
