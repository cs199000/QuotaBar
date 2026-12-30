# QuotaBar 协作入口

- QuotaBar 后续修改仅针对 macOS。跳过 iOS 目录，不读取、检索、索引、修改或测试 iOS 代码，也不评估 iOS 兼容性。共享模块只按 Mac 端需求查阅和验证，以节省上下文和操作。
- 先用 `git status --short` 确认已有改动。按任务查 [维护指南](docs/maintenance.md) 和 [文件索引](docs/files.md)，实现约束查 [ARCHITECTURE.md](ARCHITECTURE.md) 的 Rules，模块依赖以 Package.swift 为准。
- 保持 QuotaModel 仅依赖 Foundation。把服务商解析和可独立测试的业务逻辑放在 QuotaCore，界面、窗口和刷新调度放在 QuotaBar。改共享格式时核对Mac 端历史数据和读取逻辑。
- 凭据和真实响应不得写入日志、测试样例或文档。使用脱敏或合成样例。新增服务商按 ARCHITECTURE.md 末尾清单核对。
- 增删或移动源码、脚本、工程配置后运行 `python3 Scripts/project_index.py`。入口或依赖变化时同步更新维护指南。
- 提交前运行 `python3 Scripts/project_index.py --check` 和 `python3 Scripts/lint_rules.py`。Swift 改动运行相关测试及构建，界面改动参考 CI 快照步骤。说明未能执行的检查和原因。
