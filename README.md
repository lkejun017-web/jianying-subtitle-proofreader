# 剪映字幕校对 · Jianying Subtitle Proofreader

[English](README.en.md) · [使用示例](#试一遍) · [Skill 指令](SKILL.md) · [下载](https://github.com/lkejun017-web/jianying-subtitle-proofreader/releases/latest)

把演讲稿交给 Codex，让它对照剪映识别出来的字幕，找出同音错字、漏词和需要回听的句子。可以先看差异，再决定哪些字要改。默认保留原来的断句和时间轴。

| 同一份原稿 | 剪映里的两条字幕 | 校对结果 |
| --- | --- | --- |
| 今天我们走进校园，体验字幕校对。 | ① 今天我们走进校园 | 保留 |
| ↳ 接上句 | ② 体验字幕校**队** | 体验字幕校**对** |

如果稿子写「十五家」，字幕却是「五十家」，应先听音频。没有把握时，保留原字幕并单独列出。

## 两种用法

|  | 在剪映里校对 | 校对 SRT 文件 |
| --- | --- | --- |
| 需要 | Mac、剪映专业版、可操作本机应用的 Codex | UTF-8 SRT 和 Python 3.9+ |
| 原稿 | Word DOCX、TXT、Markdown 或直接粘贴 | DOCX、TXT、Markdown |
| 交付 | 差异清单，或按要求修改指定工程并复核 | 差异清单或新的 SRT 文件，原文件保留 |
| 验证 | 回读字幕列表，核对实际片段边界与基础样式 | 逐条核对编号、时码、文本和未改行 |

同一份 Skill 支持中文和英文指令。剪映界面操作依赖 Codex 的桌面控制能力，按系统提示授权。官方剪映 MCP 可协助定位工程。单独使用 MCP 的逐条写回、Windows 桌面操作和 WorkBuddy 兼容性尚未验证。无需 Docker。

## 安装

将仓库克隆到个人技能目录，或下载发布包，把含有 `SKILL.md` 的 `jianying-subtitle-proofreader` 文件夹放到 `~/.codex/skills/`。二选一即可。

```sh
git clone https://github.com/lkejun017-web/jianying-subtitle-proofreader.git "${CODEX_HOME:-$HOME/.codex}/skills/jianying-subtitle-proofreader"
```

打开一个新的 Codex 对话。若列表尚未刷新，重启 Codex。做长片前，建议先在剪映复制一份草稿。

## 直接发给 Codex

**先查后改**

> 用 $jianying-subtitle-proofreader 对照附件中的演讲稿，核对剪映当前时间线的识别字幕。先列出原句、建议和理由，标出数字和专名的疑问，暂时不要修改。

**在副本中修改**

> 用 $jianying-subtitle-proofreader 处理我已打开的剪映草稿副本。如无字幕，先识别普通话。对照原稿，只修正确定的错字，保留口述内容、时间轴、断句和样式。改完回读核实，单列不能确认的地方。

**只校对文件**

> 用 $jianying-subtitle-proofreader 校对这份 SRT 和 Word 原稿。另存一份修订字幕，核对全部时码，不要操作剪映。

## 试一遍

在仓库根目录执行以下命令。示例使用合成文稿，修改清单已事先准备好，方便复现。脚本只访问指定文件，不调用外部模型。使用 Codex 或剪映识别时，数据处理取决于对应服务。

```sh
python3 -B scripts/proofread.py review examples/before.srt examples/manuscript.txt
python3 -B scripts/proofread.py apply examples/before.srt examples/edits.json corrected.srt
python3 -B scripts/proofread.py verify examples/before.srt examples/edits.json corrected.srt
```

预计定位第 2 和第 4 条差异，最后显示 `verified_rows: 4` 和 `timing: matched`。重复运行时请换用新文件名。修改清单里的 `row` 从 1 开始按出现顺序计数，`before` 必须逐字匹配。脚本会拒绝重复行号、过期原文、修改换行数和覆盖现有文件。它不会直接改动剪映。

## 验证范围

- 在剪映专业版 12.0.0 的 Mac 上，使用 10.5 秒、30 帧/秒的合成语音样片验证了桌面操作。剪映把三句识别成四条。人为加入两处同音错字，修正并增加一个逗号后关闭重开，八个起止点均未移动。抽查一条基础样式未见变化。
- 重开工程后，时间线文字的读取顺序发生了变化，隐藏轨的文字仍会出现。Skill 通过右侧「字幕」列表定位目标。长片滚动、复杂花字、动画和其他软件版本仍需验证。
- 文件比对会忽略空白和部分标点，重复语句可能错位。超过 16,000 个规范化字符时需分段比对。DOCX 读取正文与表格，不做图片识别。SRT 无法承载剪映的全部样式。
- 开发者可在仓库根目录运行 `python3 -B -m unittest discover -s tests`，测试均使用临时文件。

本项目为独立的 Codex Skill，与剪映官方无隶属关系。
