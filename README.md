# Project Handoff · 跨对话续接

[中文](#中文) · [English](#english)

## 中文

**换个对话继续，不用重讲一遍。** 这个 Codex Skill 把散在多个对话里的决定变成一份接手说明：以哪份文件为准、哪些决定已经定了、哪些结果还没核实、接下来交付什么。

比如，旧对话说用 ZIP，后来你指定了解压后的批准稿。交接就应该明确批准稿才是底稿，而不是挑修改时间最新的文件。两页试排也不等于全册做完。

**试用：** 把 [中文版](SKILL.zh-CN.md) 保存为 `project-handoff/SKILL.md`，放进你的 Codex skills 目录，或把文件直接交给 Codex 读取。任选一种语言即可。

> 用 project-handoff 整理这两段对话。写清哪份文件为准、哪些地方已经确认、下一步交付什么。先只做交接，不另开任务。

[用虚构案例试一遍](TRY-IT.md#中文测试) · [MIT 许可](LICENSE)

**可选只读检查：** 在完整仓库中运行 `python scripts/preflight/demo.py`，复跑文件不可读、版本不符、同项任务活跃和证据不全等场景。不改源稿，不启动任务。详见[字段与使用说明](references/preflight.zh-CN.md)。

## English

**Pick up a project in a new chat without starting over.** This Codex skill turns scattered decisions into a usable handoff: the source of truth, what was decided, what remains unverified, and what to deliver next.

If an older chat says to use a ZIP but you later designate the approved file inside it, the handoff should point to that file. A two-page proof does not mean the full report is finished.

**Try it:** Save the [English skill](SKILL.md) as `project-handoff/SKILL.md` in your Codex skills folder, or give the file to Codex to read directly. Use either edition, not both.

> Use project-handoff to consolidate these two chats. Identify the source of truth, confirmed decisions, and the next deliverable. Write the handoff without starting a new task.

[Try a fictional case](TRY-IT.md#english-test) · [MIT license](LICENSE)

**Optional read-only preflight:** Run `python scripts/preflight/demo.py` from the full repository. The demo covers inaccessible inputs, mismatched versions, active work, and incomplete evidence. It does not edit approved sources or launch tasks. See the [schema and integration guide](references/preflight.md).
