# Jianying Subtitle Proofreader

[简体中文](README.md) · [Try the example](#try-the-example) · [Skill instructions](SKILL.md) · [Download](https://github.com/lkejun017-web/jianying-subtitle-proofreader/releases/latest)

Give Codex a manuscript and the captions from Jianying. Review transcription mistakes, missing words and passages that need a second listen. Ask for a report first or have Codex apply clear corrections while keeping the original cue boundaries.

| One sentence in the manuscript | Two caption rows | Result |
| --- | --- | --- |
| Today we will review the final draft. | ① Today we will review | Keep |
| ↳ Same sentence | ② the final **raft** | the final **draft** |

If the script says “fifteen” and the captions say “fifty”, check the recording. Leave uncertain wording in place and flag it for review.

## Two workflows

| | Live in Jianying | SRT file |
| --- | --- | --- |
| Requirements | macOS, Jianying Pro and Codex with local desktop control | UTF-8 SRT and Python 3.9+ |
| Reference | DOCX, TXT, Markdown or pasted text | DOCX, TXT or Markdown |
| Result | A report or requested edits to a selected timeline | A report or a new SRT with the source left intact |
| Checks | Read the subtitle list back, check clip boundaries and basic formatting | Verify cue numbers, timing, corrected text and unchanged rows |

One skill accepts Chinese and English prompts. Grant desktop access if prompted for live editing. The official Jianying MCP can help locate the project. MCP-only editing, Windows desktop control and WorkBuddy compatibility remain unverified. Neither workflow requires Docker.

## Install

Clone the repository into your personal skills directory, or extract the release archive and place the folder named `jianying-subtitle-proofreader` containing `SKILL.md` under `~/.codex/skills/`.

```sh
git clone https://github.com/lkejun017-web/jianying-subtitle-proofreader.git "${CODEX_HOME:-$HOME/.codex}/skills/jianying-subtitle-proofreader"
```

Start a new Codex conversation. Restart Codex if discovery has not refreshed. Make a copy of an important project before editing.

## Example prompts

**Review first**

> Use $jianying-subtitle-proofreader to compare the recognized captions on my current Jianying timeline with the attached speech. List the original lines, suggestions and reasons. Flag names and numbers. Do not edit anything yet.

**Edit a copy**

> Use $jianying-subtitle-proofreader on the duplicate draft I opened. Recognize Mandarin speech only if the timeline has no captions. Correct clear errors against the manuscript, keeping the actual speech, timing, segmentation and styling. Read the results back and flag uncertainties.

**Files only**

> Use $jianying-subtitle-proofreader to compare this SRT with the Word manuscript. Write a separate corrected SRT and verify every timecode. Leave the desktop app alone.

## Try the example

Run these commands from the repository root. The example uses a short Chinese manuscript and a prepared edit list. The Python helper operates on local files without external model calls. When you use Codex or Jianying recognition, the respective service handles its own data processing.

```sh
python3 -B scripts/proofread.py review examples/before.srt examples/manuscript.txt
python3 -B scripts/proofread.py apply examples/before.srt examples/edits.json corrected.srt
python3 -B scripts/proofread.py verify examples/before.srt examples/edits.json corrected.srt
```

Expect differences in rows 2 and 4, then `verified_rows: 4` and `timing: matched`. Use a fresh output filename for each run. The `row` in the edit list counts from 1 in reading order. Each `before` must match the complete original caption. The helper refuses duplicate rows, stale text, changes to line count and overwriting files. It does not control Jianying.

## Validation and limits

- The desktop workflow was exercised on Jianying Pro 12.0.0 for Mac with a 10.5-second synthetic Mandarin clip at 30 fps. Three sentences yielded four captions. Two deliberately introduced homophones were corrected and a comma added. After reopening, all eight cue boundaries matched and one spot check found the same basic styling.
- The timeline text order changed after reopening, and hidden text was still exposed. The skill targets the right-hand 字幕 (Captions) list. Long scrolling lists, rich text effects, animation and other app versions need further testing.
- Diff suggestions ignore whitespace and some punctuation. Repeated passages may align incorrectly. If either input exceeds 16,000 normalized characters, split both into matching sections. DOCX extraction covers body paragraphs and tables without OCR. SRT cannot represent every native style.
- Run the offline tests from the repository root with `python3 -B -m unittest discover -s tests`. They use temporary files.

This is an independent Codex skill, unaffiliated with Jianying.
