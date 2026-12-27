# Presentation Studio

**把任务书、评分标准和零散材料整理成一套能讲清楚的 PPT。** 适合课堂展示、学术汇报、竞赛答辩和团队项目。

A reusable Codex skill for planning, designing, reviewing and revising presentations.

## 0.2.0 · PPT 去 AI 味，先保住逻辑

三个并列目标可以排成三栏。输入、判断、输出如果也排成三栏，听众可能看不出判断失败后会发生什么。Presentation Studio 会先核对内容关系，再决定哪里该留、哪里该改。讲稿也一样，改掉套话的同时，要保住数字、来源、否定词和结论成立的条件。

[原稿对照与中文指南 PDF](examples/style-lab/style-review.pdf) · [下载三种可编辑样页 PPTX](examples/style-lab/study-space-styles.pptx?raw=true) · [查阅判断方法和参考资料](plugins/presentation-studio/skills/presentation-studio/references/style-review.md)

![同题对照。答辩用表格核对输入，技术讲解突出有效期，课堂开场从余座问题切入。](examples/style-lab/overview.png)

上图为封面和三种备选页面。模拟教室共 30 座，已占 12 座。记录恰好 180 秒时仍有效，超过 180 秒才隐藏数字。把“超过”改成“达到”会改变程序含义。改写后需要拿边界情况再核对一次。

```text
使用 $presentation-studio 帮我审查这份 PPT 的 AI 味。只给建议，先不要改文件。
指出哪些版式让人误解了先后或主次，哪些重复是比较数据所必需的。
把最空泛的两句改成我能在答辩时说出来的话，保留来源、条件和例外。
```

可选的本地工具能在 PPTX 里找出相邻页布局相似、同排重复容器、反复转折或结论过强的线索。在仓库根目录使用 Python 3.9 或更新版本运行，无需安装依赖。

```bash
python3 plugins/presentation-studio/skills/presentation-studio/scripts/review_pptx.py examples/study-space/output/study-space-demo.pptx --json
python3 -B -m unittest discover -s tests -v
```

工具只读取本地文件，报告不含正文摘录。它不会判断作者身份，也不会修改原稿。零提示仍需看图、读稿和核对证据。例如，旧稿第 2 页的末句重复解释了前文，结构扫描无法发现这个问题。手册里展示了实际改法。公开讨论只用来发现值得复核的现象，不能代表所有人的偏好。

## 先看一套完整示例

**《出发前，先看看哪里有空座》** 是一个 7 页、预计 4 分钟的虚构课程项目。第 4 页用可编辑流程图解释异常处理，第 5 页用原生表格核对五组模拟输入，第 6 页把其中一组结果放进界面。每页的演讲者备注都附有讲述建议和来源。

[下载可编辑 PPTX](examples/study-space/output/study-space-demo.pptx?raw=true) · [打开完整 PDF](examples/study-space/output/study-space-demo.pdf) · [查看逐页预览](examples/study-space/preview/) · [查看验收记录](examples/study-space/validation.json)

[![校园自习室余座提示，七页演示总览](examples/study-space/preview/overview.png)](examples/study-space/output/study-space-demo.pdf)

从[任务书](examples/study-space/brief.md)和[模拟输入](examples/study-space/cases.json)出发，可以沿着[逐页设计与时间分配](examples/study-space/slide-plan.json)查看内容如何落到页面上。封面[阅读室照片](examples/study-space/assets/source.json)由 Ɱ 以 CC0 1.0 发布，仅用于场景说明。

在仓库根目录运行以下命令，可核对第 5 页的五组输入与输出。只需要 Python 3。这里的通过率只描述示例程序对这五组输入的处理结果。

```bash
python3 examples/study-space/simulate.py
```

把结果与[已保存的输出](examples/study-space/simulation.json)和第 5 页对照。要让 Codex 尝试同一个任务，用下方安装方式对应的名称发起请求。

```text
使用 $presentation-studio，读取 examples/study-space/brief.md 和 cases.json。
运行同目录中的 simulate.py，按结果规划 7 页、约 4 分钟的课堂展示。
保留可编辑的流程图、表格和中文备注。另存为新文件，逐页检查并说明未验证项。
```

## 当前版本

0.2.0 包含 Skill 指令、七份参考规范、只读检查工具、匿名教学案例、完整示例、风格对照和 Codex 插件入口。生成演示文件需要当前环境提供相应的制作和渲染工具。

## 能做什么

| 功能 | 具体作用 |
| --- | --- |
| 内容策划 | 读取任务书、评分标准和已有材料，明确受众、时长、语言与必要内容 |
| 逻辑叙事 | 按问题、方法、证据和判断组织材料，让目录体现项目推进过程 |
| 逐页设计 | 明确每页目的、核心信息、来源、视觉形式和下一页衔接 |
| 视觉排版 | 根据内容选择流程、对比、时间轴或图文，控制层级、留白与一致性 |
| 演讲适配 | 提供适合实际英语水平的表达，统筹团队分工、交接、媒体与总时长 |
| 验收与修改 | 区分结构检查、渲染检查和实际放映，限定局部修改范围并保留旧版 |

快速模式适合普通课堂作业。精细模式适合比赛、答辩和复杂团队项目，分别在内容、风格和成品三个阶段检查，沿用已经确认的选择。

国风是可选方向之一，用户指定的模板与风格优先。案例中的人数、时长和研究结构不会自动成为其他任务的默认值。

## 安装

两种方式任选一种。已装过同名 Skill 的用户可以直接调用，避免重复安装。

### 通过 GitHub 安装插件

在支持插件命令的 Codex 环境中执行以下两行。

```bash
codex plugin marketplace add https://github.com/xinyizhang4/presentation-studio.git
codex plugin add presentation-studio@presentation-studio
```

插件安装后，在新对话中输入 `$presentation-studio:presentation-studio`。下文示例用的是单独安装时的简短名称，插件用户请替换为完整名称。示例文件位于仓库的 `examples/` 下，需要单独下载或克隆仓库。

### 本地安装单个 Skill

将仓库下载或克隆到本地，在仓库根目录执行以下命令。目标已存在时，命令会停止并保留原安装。

```bash
python3 - <<'PY'
from pathlib import Path
import os, shutil
src = Path('plugins/presentation-studio/skills/presentation-studio')
base = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex')
dst = base / 'skills' / 'presentation-studio'
if dst.exists():
    raise SystemExit(f'Already installed; compare versions before updating: {dst}')
shutil.copytree(src, dst)
print(f'Installed: {dst}')
PY
```

在下一轮会话中调用 `$presentation-studio`。

## 使用示例

```text
使用 $presentation-studio，根据任务书和评分标准做课堂展示。
英文用适合我的短句，先理清主线和每页目的，再决定页面设计。
```

```text
使用 $presentation-studio，只替换这份 PPT 的最后一段视频。
检查时长提示与相关跳转，其他内容保留，另存新版本。
```

```text
使用 $presentation-studio，审查这份研究汇报。
检查证据是否支持结论，把未能实际验证的项目单独列出。
```

## 验证范围

- 在独立目录中测试了单独安装及本地插件安装。Codex 能发现并启用两种入口。
- 已重新打开示例 PPTX，核对 7 页内容、备注、封面嵌图、流程图和测试表，并逐页查看渲染结果。
- 本次无界面 LibreOffice 导出缺失中文。公开 PDF 使用确认过的逐页画面，中文可见，文字不可选。若需编辑，请打开 PPTX。演示使用 Arial Unicode MS，缺少该字体时请检查替代字体和换行。
- 尚未在桌面 PowerPoint、WPS 或手机上实机放映。4 分钟为预计讲述时长。

结构正确不能证明放映成功。动画、视频、声音和离线链接需要在目标软件中单独测试。本仓库不附用户原始 PPT、问卷、媒体或私有对话。

## 仓库结构

```text
.agents/plugins/marketplace.json
examples/style-lab/   # 三种可编辑样页、对照指南和预览
tests/                # 检查工具的行为测试
examples/study-space/  # 任务书、输入、模拟程序、逐页设计、成品、预览和验收记录
plugins/presentation-studio/
  .codex-plugin/plugin.json
  skills/presentation-studio/
    SKILL.md
    agents/openai.yaml
    references/       # 叙事、排版、风格、演讲、验收、修改、视觉与表达审查
    scripts/          # 可选的只读 PPTX 检查工具
    examples/        # 匿名教学案例
```

## English

Presentation Studio is a Codex workflow skill for slide planning, storytelling, layout decisions, speaker support, evidence-based review and focused revisions.

Version 0.2.0 adds a [style review guide](examples/style-lab/style-review.pdf) and [three editable treatments of the same data](examples/style-lab/study-space-styles.pptx?raw=true). Use the optional local Python 3.9+ checker above to flag repeated layouts or formulaic wording. Review flags in context, preserve useful comparisons and verify thresholds after rewriting. This tool cannot identify who wrote a deck.

It supports quick and detailed workflows. Each slide has a purpose, a key message, supporting evidence, a visual form and a transition. Reviews distinguish file structure, rendered appearance and actual playback. Small revision requests preserve unrelated content and source files.

The skill works with the presentation authoring and rendering tools available in your environment. The repository excludes private source decks, survey data and media.

Use the two marketplace commands above for the plugin and invoke `$presentation-studio:presentation-studio`. Alternatively, copy the standalone skill with the Python snippet and invoke `$presentation-studio`. Both were discoverable in isolated local tests.

Explore the [seven-slide classroom demo](examples/study-space/output/study-space-demo.pdf) or [download the editable deck](examples/study-space/output/study-space-demo.pptx?raw=true). All data are fictional. Run `python3 examples/study-space/simulate.py` to reproduce the table on slide 5. The deck was reopened and the slides visually reviewed. Headless LibreOffice dropped Chinese glyphs in our test, so the PDF uses static slide renders. Native PowerPoint, WPS and mobile playback remain untested.

Contributions that include reproducible tasks, anonymized inputs, observed results and clearly stated test limits are welcome.

## License

[MIT](LICENSE). Third-party tools, fonts and media retain their own licenses.
