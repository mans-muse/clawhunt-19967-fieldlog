# Verifier（独立设计）
Python 3 标准库，零安装：`python3 verifier/verify.py <候选目录>`，退出码 0/1。
**固定 55 项清单**（verify.py 内 EXPECTED_CHECKS，四组样本分母一致）：
缺文件/缺符号是对应槽位的显式 FAIL，绝不缩小分母。覆盖：工程结构、
pubspec、7 个固定文件的括号/引号平衡、不可变 domain 模型、repository
抽象、v1->v2 迁移映射与默认值/重复 id、fail-closed（损坏数据抛错而非
静默空）+版本守卫、controller 搜索/过滤/确定性排序/校验/toggle 语义/
持久化通知、UI 分层、反规避（全局可变状态、硬编码 fixture 字符串、
桩实现、静默 catch）、Dart 测试覆盖面、独立 Python 逻辑复算 fixture
（迁移/搜索/过滤/排序/统计），以及 4 条语义硬检查：
`semantic:call-chain-wiring`（main->repository/controller->page 跨文件
调用链与 import 方向）、`semantic:old-architecture-cleared`（顶层可变
状态/遗留符号/bool done/弱类型 Map 零残留）、
`semantic:decode-data-driven`（decode 必须走 jsonDecode+迁移/fromJson
数据驱动路径，禁止按字面量 id/title 特判）、
`semantic:state-and-migration-contract`（toggle/archive/add 状态流与
迁移边界在同一函数体内齐全）。检查只认公共 API 契约与行为要素，不认
内部实现细节，不同正确实现可通过（samples/alternative）。

# 静态审计（无 SDK 时的编译前检查）
`python3 verifier/static_audit.py <候选目录>`：import/export 路径解析、
pubspec package 声明与依赖对齐、括号/引号/注释平衡、旧架构引用零残留。
这是静态审计，**不编译、不运行 Dart**，不能替代有 SDK 时的
`flutter analyze && flutter test`。本机已另用官方 Dart SDK 3.14.5 对
reference/alternative 纯 Dart 层跑 `dart analyze`（No issues found）；
Flutter 层真编译仍待 Flutter SDK 环境，见 EVIDENCE.md。
