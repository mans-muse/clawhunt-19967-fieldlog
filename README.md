# ClawHunt 19967 — Flutter 移动端 · 重构迁移 · 中等

一道完整的重构迁移题：把巡检记录 App「FieldLog」从单体 `StatefulWidget` +
全局可变列表 + v1 JSON 持久化，重构迁移为分层架构（domain / data / state / ui）
+ v2 JSON schema，并保留全部既有行为、兼容旧数据。

## 结构
- `task.md` — 任务说明（背景、目标架构、行为规格、迁移规则、验收方式）
- `workspace/` — 初始 workspace（遗留单体实现，可解析、缺陷明确可复现）
- `reference/` — 参考解（完整 Flutter 工程，分层实现 + Dart 测试）
- `verifier/` — 独立 verifier（固定 55 项清单）+ 静态审计脚本（Python 3 标准库，无需 Flutter SDK）
- `samples/evasion/` — 规避样本（硬编码 + 全局状态，应 FAIL）
- `samples/alternative/` — 不同正确实现样本（内部实现不同，应 PASS）
- `ACCEPTANCE_MATRIX.md` — 验收标准逐条映射
- `SOURCE.md` / `LICENSE` — 来源与授权说明（原创构建，MIT）
- `EVIDENCE.md` — 真实命令与原始输出（三样本自检）

## 独立启动 / 复现（无需 Flutter SDK）
```bash
python3 verifier/verify.py workspace          # 初始版：预期 FAIL（指定缺陷项）
python3 verifier/verify.py reference          # 参考解：预期 PASS
python3 verifier/verify.py samples/evasion    # 规避版：预期 FAIL
python3 verifier/verify.py samples/alternative# 不同正确实现：预期 PASS
python3 verifier/static_audit.py reference    # 静态审计：预期 CLEAN
```
四组 verifier 分母一致（均为 /55）：初始版与规避版 FAIL、参考解与替代实现 PASS。
退出码：PASS=0，FAIL=1。有 Flutter SDK 时另可运行参考解自带测试：
```bash
cd reference && flutter pub get && flutter test && flutter analyze
```
（本机已用官方 Dart SDK 3.14.5 对 reference 与 samples/alternative 的纯 Dart 层
`lib/domain lib/data` 跑 `dart analyze`：均为 No issues found；全量 Dart 文件经
`dart format` 解析/格式化。无 Flutter SDK，`flutter test/analyze` 与 UI/state/main
层真编译未在本机执行，见 EVIDENCE.md 如实说明；verifier 的静态+逻辑检查不依赖
SDK，环境可独立启动、稳定复现。）
