# 桌面操作说明 · Desktop guide

## 中文

仅用于用户选择的桌面操作。纯 MCP 任务跳过此页。

1. 将操作范围限定在目标剪映窗口。确认实际执行的组件能读取该窗口。WorkBuddy 5.13.2 的「设置 → 智能体 → 电脑应用操控」使用独立的 WorkBuddy Computer Use 组件。主程序已有授权时，组件仍可能提示权限不足。报告具体受阻步骤，不自行改系统设置。
2. 已有识别字幕就复用。确需识别时，按主流程的授权条件，在「字幕 → 智能识别 → 识别字幕」点一次「开始识别」，不要勾选清空。观察进度和新增字幕。若没有反应，不按旧截图坐标重复点击。选轨失败时，提示用户选中一条识别字幕并打开右侧「字幕」列表。
3. 从当前辅助功能树读取列表中的可编辑文本栏，结合可见行号定位，排除搜索框、隐藏文字和焦点提示。时间线的 `MTLSText` 可能混入标题、重复项，重开后顺序也可能改变，仅用于交叉核对。长列表滚动时相邻屏保留重叠行，以行号和上下文衔接。
4. 每次重新定位目标控件，核准原文后整栏赋值。WorkBuddy 可按组件说明使用 `workbuddy-computer-use` 的 `run_js` 和 AX `setField`，其他客户端使用本身提供的等效操作。仅能用视觉定位时，先确认焦点确实在该行。**不要按 Tab 或回车移焦。** 单击另一条已确认的字幕栏移开焦点，不输入字符。只有一条时使用已知安全的失焦操作，无法确定就停下。
5. 读回真实字段和时间线。实测中 Tab 曾插入末尾制表符，组件回读却未显示。若无法取得原始空白，标记该项未验证。可结合时间标尺和片段边界检查起止帧，留意其他轨道也会贡献切点。不得擅自关闭或重开工程。

## English

Use only for user-selected desktop operation. Skip this guide for MCP-only tasks.

1. Limit actions to the target Jianying window. Confirm the component doing the work can observe it. In WorkBuddy 5.13.2, 设置 → 智能体 → 电脑应用操控 uses a separate WorkBuddy Computer Use component. It may lack access even when the parent app has permission. Report the blocked step and leave system settings unchanged.
2. Reuse existing captions. When recognition is needed and authorized under the main procedure, use 字幕 → 智能识别 → 识别字幕 and press 开始识别 once. Leave clearing unchecked. Watch for progress and new captions. Avoid repeated clicks from old screenshots. If selection fails, ask the user to select a recognized clip and open the right-hand 字幕 list.
3. Read editable fields from the current accessibility tree and match visible row numbers. Exclude search fields, hidden text and repeated focus hints. Timeline `MTLSText` can include titles and duplicates or change order after reopening. Use it only for corroboration. Scroll with overlapping rows and align by ordinal and context.
4. Reacquire each field and check its original text before setting the whole value. In WorkBuddy, follow the component's instructions for `run_js` and AX `setField` in `workbuddy-computer-use`. Other clients can use equivalent setters. For visual positioning, confirm focus on the exact row first. **Avoid Tab and Enter to move focus.** Click another confirmed caption field without typing. For a single cue, use a known safe blur action or stop if uncertain.
5. Inspect the actual fields and timeline. In one test, Tab inserted a trailing tab that the component omitted from readback. Mark whitespace unverified if raw values are unavailable. Match ruler edit points to cue boundaries, since other tracks also contribute edit points. Do not close or reopen a project without permission.
