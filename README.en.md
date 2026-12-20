# Jianying Subtitle Proofreader

[简体中文](README.md) · [Download](https://github.com/lkejun017-web/jianying-subtitle-proofreader/releases/latest) · [Bilingual instructions](SKILL.md) · [WorkBuddy results](#workbuddy-results)

Give your agent the manuscript and the captions recognized by Jianying. It compares phrases across cue boundaries and flags passages that need another listen. Review is the default. Request corrections explicitly to fix clear transcription errors while keeping segmentation, line breaks and timing.

| Manuscript | Recognized captions | Suggestion |
| --- | --- | --- |
| Today we will review the final draft. | ① Today we will review | Keep |
| ↳ Same sentence | ② the final **raft** | the final **draft** |

**v1.1.0 defaults to your connected Jianying MCP service.** Use the same bilingual instructions across clients and models. Codex, Docker and desktop control are optional. The skill supplies the proofreading procedure. Your configured MCP service connects to Jianying and determines which actions are available. Per-cue editing over MCP alone remains unverified in this release.

## Setup

1. Download `jianying-subtitle-proofreader-v1.1.0.zip` from the release page and extract it. Keep the skill folder intact. Back up any local customizations before upgrading.
2. Choose a loading method below. Select your existing Jianying service for MCP tasks, or supply an SRT directly for file work.
3. Start a new conversation and attach the manuscript. Name the draft or attach the captions. Choose a prompt below. Use a duplicate for important projects.

| Client | How to load the instructions |
| --- | --- |
| Agent with skill support | Import the `jianying-subtitle-proofreader` folder containing `SKILL.md` as directed by your client |
| MCP client without a skill loader | Attach [SKILL.md](SKILL.md) as instructions or paste the English procedure into the conversation. The core workflow runs without local scripts |
| WorkBuddy | Place the folder under `~/.workbuddy/skills/` and search for `jianying-subtitle-proofreader` in a new task |
| Codex | Place the folder under `~/.codex/skills/` or your custom `$CODEX_HOME/skills/` and start a new conversation |

### Review only

> Follow the Jianying Subtitle Proofreader instructions. Use only the connected Jianying MCP service to compare the recognized captions in “Campus interview copy” with the attached manuscript. List row numbers, original wording, suggestions and reasons. Flag names and numbers for listening. Leave the project unchanged.

### Correct a duplicate

> Use only Jianying MCP on the recognized captions in “Campus interview copy”. Fix clear transcription errors against the manuscript. Preserve spoken wording, segmentation, timing and style. Fetch the result again to verify the changes. If editing is unavailable, give me a change list. Avoid desktop control.

### Files only

> Compare this SRT with the Word manuscript and save a separate corrected SRT. Preserve numbering, timing, line breaks and punctuation style. Check untouched rows and list uncertainties. Leave Jianying alone.

## Interpreting results

- **Review reports** give row numbers, originals, suggestions, reasons and questions for listening. Partial reports should specify coverage.
- **Project edits** should identify the resulting draft or revision and check both changed and untouched rows. Report unavailable checks for timing, style or trailing spaces. If a service returns only a task receipt, report job status.
- **File edits** produce a separate SRT and a change list. The original file and the Jianying project stay intact. SRT cannot represent every native style.

## WorkBuddy results

Earlier tests used DeepSeek-V4.1-Flash. Other models can follow the instructions. The desktop tests used WorkBuddy Computer Use. They did not exercise the MCP-only workflow.

| Scenario | Observed result |
| --- | --- |
| WorkBuddy 5.12.3 with Word and SRT | Corrected two errors in six cues. All 12 boundaries and line breaks matched. The agent kept 38 in the captions and flagged 36 in the manuscript for listening |
| WorkBuddy 5.13.2 with Jianying Pro 12.0.0 on macOS | Codex started recognition on a 10.5-second synthetic recording and opened the right-hand caption list. WorkBuddy independently corrected two seeded errors, 校队 → 校对 and 原高 → 原稿. Codex reopened the project and independently confirmed all four texts and eight boundaries |
| Separate punctuation exercise | Edited only the final row, leaving three hidden text clips untouched. Tab inserted a trailing tab that the component omitted from readback. Setting the entire field and clicking a different cue removed it, confirmed after reopening |

Automatic track selection and starting recognition proved unreliable in WorkBuddy. For desktop mode, complete recognition and open the right-hand 字幕 (Captions) list first. See the [desktop guide](references/desktop.md) and watch for separate component permissions and credit prompts. Seeded errors test correction only. Long scrolling lists, complex styling, animations and Windows desktop control remain untested.

## Optional local helper

Run the following from the repository root with Python 3.9+ and its standard library. The example uses a synthetic Chinese manuscript and a prepared edit list. The helper processes the specified files locally without external models or Jianying control.

```sh
python3 -B scripts/proofread.py review examples/before.srt examples/manuscript.txt
python3 -B scripts/proofread.py apply examples/before.srt examples/edits.json corrected.srt
python3 -B scripts/proofread.py verify examples/before.srt examples/edits.json corrected.srt
```

Expect differences at positions 2 and 4, then `verified_rows: 4` and `timing: matched`. Choose a fresh output filename on subsequent runs. The edit list uses one-based positions for `row` and exact original text for `before`. The helper rejects duplicate positions, stale text, line-count changes and overwriting existing files.

Comparison ignores whitespace and some punctuation. Repetitions can misalign. Split inputs longer than 16,000 normalized characters into corresponding sections. Manuscripts can be TXT, Markdown or DOCX body paragraphs and tables. Extract image text separately. Run offline tests with `python3 -B -m unittest discover -s tests`.

This independent skill is unaffiliated with Jianying.
