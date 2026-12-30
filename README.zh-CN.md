<div align="center">

<img src="assets/banner.zh-CN.svg" alt="StrataQuotaForge · 权重相同，容量不同" width="100%">

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/StrataQuotaForge/actions/workflows/ci.yml)

</div>

**按分层权重与容量限制分配固定样本预算，抽样前识别不可行的配额方案。**

[交互演示](#交互演示) · [快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

## 一分钟试跑

两层库存分别为 3 和 50，要抽取 8 个样本。等权目标是每层 4 个，较小的一层只能取 3 个，剩余 5 个分给另一层。

在仓库根目录用 Python 3.11 或更高版本运行

```bash
python strataquotaforge.py examples/weights.json --json
```

[输入](examples/weights.json) → [完整报告](examples/weights.report.json)，`PASS`，退出码 `0`。

<details>
<summary>查看 JSON 示例</summary>

输入

```json
{"budget":8,"strata":[{"id":"rare","available":3},{"id":"common","available":50}],"target_weights":{"rare":1,"common":1}}
```

报告中的 `summary`

```json
{"budget":8,"allocated":8,"strata":2,"at_upper_bound":1}
```

</details>

<img src="assets/concept.zh-CN.svg" alt="平均目标为每层 4 个，稀有层只有 3 个可用。剩余的名额给普通层，最终分配为 3 和 5。" width="100%">

> 解释最终比例前，先核对上限。在示例中把预算从 8 改成 6，两层就能各分到 3 个。

## 目标权重与硬性上下界

`target_weights` 为每个分层 ID 指定一个 1 到 10⁹ 的整数。省略时按库存比例分配。从各层下限出发，每次把一个名额给仍有容量且 `预算 × 权重 − 已分配数 × 权重总和` 最大的层。差额相同时按分层 ID 升序选择。所有权重同倍放大不改变结果。

`details.quotas` 为 `{"common":5,"rare":3}`，`at_upper_bound` 统计已达上限的层数。权重不会突破实际库存或声明的上下界。预算超出可行范围时仍需复核。工具只给出数量，不挑选具体样本。

## 交互演示

在本地打开 [demo/index.html](demo/index.html)，点击右上角的 **简体中文**。页面默认载入 **指定权重** 样例。

将样本预算改为 6，稀有层与普通层就会各得到 3 个名额。

<img src="assets/browser.png" alt="给定抽样总量，核对各层配额和容量限制。" width="100%">

[观看中文演示](assets/walkthrough.zh-CN.mp4) · 13.5 秒，无声，中文字幕。

## 为什么用 StrataQuotaForge

- 配额下界之和超过预算。
- 稀有组容量不足。
- 直接舍入使总数偏离预算。

## 工作原理

budget 为 0 到 100000 的整数。strata 提供唯一 id、available 和可选 min、max。先检查可行范围，再分配整数配额。

## 快速开始

也可以打开 [demo/index.html](demo/index.html)，切换到中文后任选三组样例之一，或编辑 JSON 并点击 **重新分析**。

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python strataquotaforge.py examples/clean.json
python -m pip install .
strataquotaforge examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
strataquotaforge examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="StrataQuotaForge 终端实录，clean.json 退出码 0，flagged.json 退出码 1" width="100%">

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "budget": 0,
  "minimum_feasible": 1,
  "maximum_feasible": 10
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
strataquotaforge examples/clean.json --json > report.json
```

## 输入与输出

输入为 UTF-8 JSON 对象。各字段的约束见上方工作原理。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `budget` | `5` | `1` |
| `strata` | 数组 (2) | 数组 (2) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `budget` | `5` | `1` |
| `allocated` | `5` | — |
| `strata` | `2` | — |
| `minimum_feasible` | — | `2` |
| `maximum_feasible` | — | `6` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
strataquotaforge [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

只计算数量，不选择样本或保证组间独立。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，仅用标准库，版本 0.1.0，0BSD" width="490">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
