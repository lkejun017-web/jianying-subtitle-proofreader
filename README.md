# 剪映字幕校对 · Jianying Subtitle Proofreader

[English](README.en.md) · [下载最新版](https://github.com/lkejun017-web/jianying-subtitle-proofreader/releases/latest) · [中英文指令](SKILL.md) · [WorkBuddy 实测](#workbuddy-实测)

把原稿和剪映识别出的字幕交给智能体。它会按上下文找出错别字，单列需要回听的内容。默认先出报告，明确要求改错后才修改，保留原来的断句、换行和时间轴。

| 原稿 | 识别字幕 | 校对建议 |
| --- | --- | --- |
| 今天我们走进校园，体验字幕校对。 | ① 今天我们走进校园 | 保留 |
| ↳ 同一句 | ② 体验字幕校**队** | 体验字幕校**对** |

**v1.1.0 默认通过已连接的剪映 MCP 工作。** 同一份中英文指令可以交给不同客户端和模型，无需安装 Codex、Docker 或电脑操控组件。Skill 提供校对流程，连接剪映由客户端配置的 MCP 服务负责。具体能执行哪些操作取决于该服务。此版本未验证纯 MCP 逐条写回。

## 安装和使用

1. 下载发布页中的 `jianying-subtitle-proofreader-v1.1.0.zip` 并解压，保留内层 `jianying-subtitle-proofreader` 文件夹及其目录结构。更新前如有自定义改动，先保存旧版。
2. 按客户端选择一种加载方式。使用 MCP 时，选用你已连接的剪映服务。使用文件时可直接提供 SRT。
3. 新建会话，附上原稿和目标草稿名或字幕文件，选用下方提示词。正式修改前建议在剪映中复制草稿。

| 客户端 | 如何加载 |
| --- | --- |
| 支持 Skill 的智能体 | 按客户端约定导入含有 `SKILL.md` 的 `jianying-subtitle-proofreader` 文件夹 |
| 支持 MCP、没有 Skill 目录的客户端 | 将 [SKILL.md](SKILL.md) 作为指令附件，或将其中的中文流程粘贴进会话。主流程不依赖本地脚本 |
| WorkBuddy | 放入 `~/.workbuddy/skills/`，在新任务中搜索 `jianying-subtitle-proofreader` |
| Codex | 放入 `~/.codex/skills/` 或自定义的 `$CODEX_HOME/skills/`，新开对话加载 |

### 先核对，只出报告

> 使用剪映字幕校对 Skill，只通过已连接的剪映 MCP，核对草稿「校园采访副本」的识别字幕和附件原稿。按行列出原文、建议和理由，把需要回听的数字和专名单列，暂时不要修改。

### 在副本中改错

> 只通过剪映 MCP 处理「校园采访副本」的识别字幕。对照原稿，只改确定的错字，保留原来的口述、分段、时间和样式。修改后从结果中重新读取字幕并复核。无法写回时给我修改清单。不要调用电脑操控。

### 只校对文件

> 按 Word 原稿校对这份 SRT，另存一份修订字幕。保留所有编号、时间码、换行和标点风格，核对未改行，存疑内容单列。不要操作剪映。

## 怎样看结果

- **差异报告**列出行号、原文、建议、依据和待回听项。若只能取得部分字幕，报告应注明已覆盖的范围。
- **工程内修改**应指出实际修改的草稿或新版本，复核改动行和未改行。时间、样式或尾随空白无法核实时须单列。仅收到任务回执时只报告任务状态。
- **文件校对**交付新 SRT 和修改清单。原文件保留，剪映工程不会随之更新。SRT 无法保存所有剪映样式。

## WorkBuddy 实测

以下是前期测试结果，使用 DeepSeek-V4.1-Flash。模型可以更换。桌面测试使用 WorkBuddy Computer Use，纯 MCP 流程未参与这次测试。

| 场景 | 观察结果 |
| --- | --- |
| WorkBuddy 5.12.3，Word 和 SRT | 6 条字幕中修正 2 处错字，保留换行和 12 个起止点。字幕写 38、原稿写 36 的地方保留原文并标记回听 |
| WorkBuddy 5.13.2，macOS 剪映专业版 12.0.0 | 使用 10.5 秒合成样片。由 Codex 启动识别并打开右侧字幕列表，随后 WorkBuddy 独立找出两处人工加入的错字，将「校队」改为「校对」、「原高」改为「原稿」。Codex 重开工程独立复核，4 条文字符合预期，8 个起止点未移动 |
| 另一次标点测试 | 只改末行，3 条隐藏文字保持原样。曾因 Tab 多出制表符，组件回读未显示。整行赋值后点击另一条字幕移焦，重开后核实无多余字符 |

WorkBuddy 自动选轨和自动启动识别未稳定跑通。选择桌面模式时，建议先完成识别并打开右侧「字幕」列表，参见[桌面操作说明](references/desktop.md)。注意组件单独授权和积分提示。样片中的人工错字只用于检验纠错。长列表、复杂花字、动画和 Windows 桌面操作尚未验证。

## 可选的本地脚本

从仓库根目录运行，使用 Python 3.9+ 标准库。示例使用合成文稿和预先准备的修改清单。脚本仅处理指定文件，不调用外部模型或操控剪映。

```sh
python3 -B scripts/proofread.py review examples/before.srt examples/manuscript.txt
python3 -B scripts/proofread.py apply examples/before.srt examples/edits.json corrected.srt
python3 -B scripts/proofread.py verify examples/before.srt examples/edits.json corrected.srt
```

示例差异在第 2、4 条。最后应显示 `verified_rows: 4` 和 `timing: matched`。重复运行请使用新输出文件名。清单中的 `row` 按字幕出现顺序从 1 开始，`before` 必须逐字匹配。脚本会拒绝重复行号、过期原文、换行数变化和覆盖现有文件。

比对会忽略空白和部分标点，重复句可能错位。超过 16,000 个规范化字符时分段比对。原稿可用 TXT、Markdown、DOCX 正文及表格，图片文字需先提取。开发者可运行 `python3 -B -m unittest discover -s tests` 执行离线测试。

本项目为独立 Skill，与剪映官方无隶属关系。
