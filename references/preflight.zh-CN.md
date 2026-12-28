# Handoff Preflight / 续接前置核查
跨对话续接 Skill 的只读原型。不改项目文件、不启动任务、不发布。Python 3.9+，仅标准库。

## 先查指定的那个文件
交接清单填 work_key 和 approved_file.path。path 是接手机器上的路径，可绝对，也可相对于清单本身。只尝试打开这一路径并读完字节，不搜相近文件、不沿用更新草稿。可选择附上从可信的批准记录取得的 approved_file.sha256；不要拿候选文件自己算出的指纹当成批准依据。读到但没有批准指纹，只报“可读，版本未核”；打不开不等于另一台机器上的文件不存在。最后一级符号链接不认作批准文件。远端网页、Drive 原生文档与跨机传输须由授权连接器先取回；脚本不拿链接或目录列表当可读证据。

## 再查同一项工作
work_key 用稳定的「项目 / 批准版本 / 操作与范围」标识。仅凭标题相似不能判定同项。接手者通过授权服务查由交接明确绑定的任务，保留实际查询时刻和返回的状态。codex_snapshot.py 接收一个可信的 work_key 与 thread_id 绑定，以及带 observed_at 和 response 的真实“按线程读状态”返回。只提取匹配线程的最新 turn；连接错误、ID 不符或状态不明不应补写成完成。只查到一个任务，没有权威来源证明这就是全部相关任务，故 scope_complete 永远为 false。要认定完整覆盖，须由负责该范围的登记簿或服务确认，包括分页和各已绑定任务在内，不能从只看一条结果推断。

- 观测新鲜且确认同项在跑、排队或等待批准：报告活跃，不另开。
- 观测过期、缺失、清单不完整、scope/work_key 不符或状态不明确：报告未确认。保留可能的阻塞，不把“没看见”写成“没有”。
- 仅对新鲜且范围完整的快照，才可报告“当时未观察到活跃任务”。这既不是开工授权，也不是防并发锁；若以后实现启动，仍须重查并由服务提供去重或原子认领。两项过关仅表示只读前置条件通过，不替代用户意图和权限。

## 复跑虚构示例
在仓库根目录先运行 `python scripts/preflight/demo.py`，或进入 `scripts/preflight/` 逐项运行：

    python codex_snapshot.py examples/codex-binding.json examples/codex-active-capture.json
    python preflight.py examples/manifest.json --tasks examples/tasks-active.json --fixture-as-of 2026-12-28T07:00:20Z
    python preflight.py examples/missing.json --tasks examples/tasks-complete-scope.json --fixture-as-of 2026-12-28T07:00:20Z
    python preflight.py examples/wrong-version.json --tasks examples/tasks-complete-scope.json --fixture-as-of 2026-12-28T07:00:20Z
    python preflight.py examples/manifest.json --tasks examples/tasks-complete-scope.json --fixture-as-of 2026-12-28T07:00:20Z
    python test_preflight.py

依次应看到：同项活跃、批准稿不在本机、指纹不符、两个检查通过。前三个退出码 1 是预期；通过为 0，输入错误为 2。实际使用不带 --fixture-as-of，默认状态有效期 120 秒；按工作场景可调。程序只向标准输出发 JSON，用户可自行重定向到副本。

## 本轮验收
19 项回归测试通过。另用真实已归档文件验证精确路径和 SHA-256，用连接器实时读取已知 Codex 线程，核实该线程的上一轮已完成。只查到这一条线程，程序仍输出重复检查「未确认」；并未扫描所有线程或把该结果当启动许可。附件中的示例均为虚构，没有附上用户正文、任务列表或原路径。
