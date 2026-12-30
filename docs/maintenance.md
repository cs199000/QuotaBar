# QuotaBar macOS 维护指南

[文件索引](files.md) · [工程清单](../Package.swift) · [设计规则](../ARCHITECTURE.md#rules) · [CI](../.github/workflows/ci.yml)

## 从修改目标找到代码

下表中模块目录均在 `Sources/` 下。测试位于 [QuotaCoreTests](../Tests/QuotaCoreTests)，测试类名可能与文件名不同。

| 要改什么 | 从哪里开始 | 核对什么 |
| --- | --- | --- |
| 启动、菜单栏点击、面板布局 | [QuotaBarApp](../Sources/QuotaBar/QuotaBarApp.swift) → [StatusItemCoordinator](../Sources/QuotaBar/StatusItemCoordinator.swift) → [MenuPanel](../Sources/QuotaBar/MenuPanel.swift) | 图标看 MenuBarIcon，卡片看 ProviderCardView，窗口行为和视图分别验证 |
| 读取额度、刷新失败 | [UsageStore](../Sources/QuotaBar/UsageStore.swift) 的 refreshNow → [ProviderRegistry.make](../Sources/QuotaCore/Providers/ManusDeepSeekGrokProviders.swift) → [服务商实现](../Sources/QuotaCore/Providers) 的 fetch | 先区分请求、解析和展示问题。余额和重置另查 UsageStore+Balance 与 UsageStore+Resets |
| 新增服务商 | [ProviderID](../Sources/QuotaModel/Models.swift)、[QuotaProvider](../Sources/QuotaCore/QuotaProvider.swift)、上述注册表 | [完整步骤](../ARCHITECTURE.md#adding-a-provider) 和 [FormattingTests 中的 ProviderRegistryTests](../Tests/QuotaCoreTests/FormattingTests.swift) |
| 设置、账户、凭据 | QuotaBar 的 SettingsView 和对应 Settings…Pane，QuotaCore 的 ConfigStore、Keychain、LocalCredentials | 检查旧配置迁移、缺失凭据和写入失败 |
| 提醒、重置、费用 | QuotaCore 的 Alerts、ResetSchedule、Resets、Cost、Pricing、UsageArchive | 检查跨窗口时间、缺失数据、历史记录和计价回归 |
| 本地 API、Claude Code 事件 | QuotaBar 的 LocalAPIServer 对照 QuotaCore 的 LocalAPIRequest。独立进程 [QuotaBarHook](../Sources/QuotaBarHook) 对照 ClaudeHookInstaller | 请求解析、传输字段和打包内容 |
| 同步和共享数据 | QuotaBar 的 CloudSyncCenter、RelaySyncCenter 对照 [QuotaCloud](../Sources/QuotaCloud)、[QuotaRelay](../Sources/QuotaRelay) | [QuotaModel](../Sources/QuotaModel) 的读数结构、编码兼容性和 Mac 端同步逻辑 |
| 文案、样式、资源 | QuotaModel 的 L10n，QuotaBar 的 DesignTokens、PanelTheme 和 [运行资源](../Sources/QuotaBar/Resources) | [Assets](../Assets) 存原图与说明素材，[根目录 Resources](../Resources) 存应用信息和权限声明 |

## 模块依赖

箭头表示左侧直接依赖右侧。SwiftPM 使用 Swift 6 工具链，各目标使用 Swift 5 语言模式。

```text
QuotaBar → QuotaCore → QuotaRelay → QuotaModel
         → QuotaCloud → QuotaModel
QuotaCore → QuotaModel
QuotaBarHook    独立可执行文件
QuotaCoreTests → QuotaCore / QuotaModel / QuotaCloud / QuotaRelay
```

维护和索引仅覆盖 Mac 端及其依赖。官网与 Quota Run 服务端在其他仓库。

## 本地验证

在仓库根目录执行。完整构建需要带 macOS 26 或更新 SDK 的 Xcode。用 `xcode-select -p` 查看当前工具链。若已安装完整 Xcode，可在当前终端设置 `export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer`，路径按实际安装位置调整。

```sh
python3 Scripts/project_index.py --check
python3 Scripts/lint_rules.py
swift build --enable-index-store
swift test --filter ProviderRegistryTests
swift test
```

只有 Command Line Tools 时，可运行 `swift build --target QuotaCore --enable-index-store` 验证核心依赖并生成本地编译索引。SwiftUI 宏和 XCTest 仍需完整工具链。编译索引在被 Git 忽略的 .build 下，随构建刷新。

[dev.sh](../Scripts/dev.sh) 会结束正在运行的 QuotaBar 并启动调试程序。验证通知、登录项或应用图标时使用 [打包流程](../ARCHITECTURE.md#build)。界面快照命令见 CI 的 Render UI snapshots 步骤。

## 维护文件索引

运行 `python3 Scripts/project_index.py` 重建 [files.md](files.md)，将它和文件变更一起提交。脚本读取 Git 已跟踪和未忽略的新文件，排除本地已删除文件。仅修改文件内容无需重建。添加新工程目录或文件类型时检查脚本中的扫描范围。CI 使用 --check 只读比对。
