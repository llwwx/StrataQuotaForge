# StrataQuotaForge

**Allocate an exact sample budget while respecting per-class bounds.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Interactive local demo

Open [demo/index.html](demo/index.html) directly in a browser. Edit the JSON and run the actual offline computation. The browser limits may be stricter than the Python API. To re-run the optional browser checks: `python -m pip install playwright`, `python -m playwright install chromium`, then `python tools/check_browser.py`.

![Browser demo](assets/browser.png)

## Why

Allocate requested counts proportionally via deterministic largest-deficit selection under per-stratum minimum/maximum bounds. Return a concrete infeasibility witness rather than silently dropping a class.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
strataquotaforge examples/clean.json
strataquotaforge examples/flagged.json --json
```

Or run without installing: `python strataquotaforge.py examples/clean.json`.

## Input contract

strata: unique id, integer available, optional min and max; budget nonnegative integer <=100000. All counts are integers. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from strataquotaforge import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
budget: 5
allocated: 5
strata: 2
exit: 0
```
### Flagged fixture

```text
budget: 1
minimum_feasible: 2
maximum_feasible: 6
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Generates quotas only; it does not choose specific data rows, nor guarantee geographic or group independence.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
