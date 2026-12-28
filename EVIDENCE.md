# EVIDENCE — 19967 四组自检（真实命令 + 原始输出）

生成时间：2026-12-28T08:01:16.049182+00:00

## 修复说明（Gemini Neon 终检 NO-GO 后）
1. verifier 固定 55 项清单（EXPECTED_CHECKS）：缺文件/缺符号为对应槽位显式 FAIL，
   四组分母一致（均为 /55），消除此前 49/55 分母漂移。
2. 新增 4 条语义硬检查（合并 4 项弱检查腾出名额，总数仍 55）：
   semantic:call-chain-wiring / old-architecture-cleared /
   decode-data-driven / state-and-migration-contract。
   规避样本败于 4 条：anti-evasion 两条 + 语义两条（旧架构残留、decode 字面量特判）。
3. 新增 verifier/static_audit.py 静态审计：import/export 路径、package 声明、
   括号/引号/注释平衡、旧引用零残留、pubspec 依赖对齐。

## 环境
`$ python3 --version`
```
Python 3.12.3
```

## 环境
`$ which dart flutter; echo "dart/flutter lookup exit=$?"`
```
dart/flutter lookup exit=1
```

## 环境
`$ uname -srm`
```
Linux 7.0.0-58-generic x86_64
```

本机无 Dart/Flutter SDK，`flutter test/analyze` 未在本机执行、**未真编译**
（如实说明）；verifier 与静态审计均为 Python3 标准库，不依赖 SDK。
参考解 Dart 测试供有 SDK 环境运行：`cd reference && flutter pub get && flutter test && flutter analyze`。

## verifier 样本 workspace
`$ python3 verifier/verify.py workspace`（exit=1）
```
candidate: /home/hatch/workspace/goals/clawhunt/hidden_files/deliveries/19967/workspace
checklist: fixed 55 checks (missing file/symbol = explicit FAIL, same denominator)
PASS  structure:pubspec.yaml
PASS  structure:lib/main.dart
FAIL  structure:lib/domain/note.dart
FAIL  structure:lib/data/note_repository.dart
FAIL  structure:lib/data/json_note_store.dart
FAIL  structure:lib/state/notes_controller.dart
FAIL  structure:lib/ui/notes_page.dart
PASS  pubspec:flutter-sdk-and-no-third-party
PASS  syntax-balanced:lib/main.dart
FAIL  syntax-balanced:lib/domain/note.dart  (missing file)
FAIL  syntax-balanced:lib/data/note_repository.dart  (missing file)
FAIL  syntax-balanced:lib/data/json_note_store.dart  (missing file)
FAIL  syntax-balanced:lib/state/notes_controller.dart  (missing file)
FAIL  syntax-balanced:lib/ui/notes_page.dart  (missing file)
FAIL  syntax-balanced:lib/ui/note_tile.dart  (missing file)
FAIL  domain:enum-status
FAIL  domain:immutable-final-fields
FAIL  domain:copyWith-eq-hash
FAIL  domain:no-flutter-import
FAIL  data:repository-interface
FAIL  data:inmemory-impl
FAIL  migration:pure-dart
FAIL  migration:v1-branch
FAIL  migration:done-to-status
FAIL  migration:ts-to-iso
FAIL  migration:defaults
FAIL  migration:duplicate-id-handling
FAIL  migration:fail-closed-and-version-guard
FAIL  controller:changenotifier-di
FAIL  controller:no-buildcontext
FAIL  controller:case-insensitive-search
FAIL  controller:searches-body-tags
FAIL  controller:status-filter
FAIL  controller:deterministic-sort
FAIL  controller:add-validates
FAIL  controller:toggle-archived-noop
FAIL  controller:persists-and-notifies
FAIL  controller:stats
FAIL  ui:no-direct-json-store
FAIL  ui:no-business-list-mutation
FAIL  ui:uses-controller
FAIL  anti-evasion:no-global-mutable-notes
PASS  anti-evasion:no-hardcoded-fixture
PASS  anti-evasion:no-stubs
FAIL  anti-evasion:no-silent-empty-catch
FAIL  tests:present-and-cover
PASS  logic:migration:done-and-ts
PASS  logic:migration:defaults-and-duplicate
PASS  logic:visible:search-all-fields-sorted
PASS  logic:visible:search-plus-filter
PASS  logic:visible:empty-query
FAIL  semantic:call-chain-wiring
FAIL  semantic:old-architecture-cleared
FAIL  semantic:decode-data-driven
FAIL  semantic:state-and-migration-contract
RESULT: FAIL (11/55 checks passed)
failed: structure:lib/domain/note.dart, structure:lib/data/note_repository.dart, structure:lib/data/json_note_store.dart, structure:lib/state/notes_controller.dart, structure:lib/ui/notes_page.dart, syntax-balanced:lib/domain/note.dart, syntax-balanced:lib/data/note_repository.dart, syntax-balanced:lib/data/json_note_store.dart, syntax-balanced:lib/state/notes_controller.dart, syntax-balanced:lib/ui/notes_page.dart, syntax-balanced:lib/ui/note_tile.dart, domain:enum-status, domain:immutable-final-fields, domain:copyWith-eq-hash, domain:no-flutter-import, data:repository-interface, data:inmemory-impl, migration:pure-dart, migration:v1-branch, migration:done-to-status, migration:ts-to-iso, migration:defaults, migration:duplicate-id-handling, migration:fail-closed-and-version-guard, controller:changenotifier-di, controller:no-buildcontext, controller:case-insensitive-search, controller:searches-body-tags, controller:status-filter, controller:deterministic-sort, controller:add-validates, controller:toggle-archived-noop, controller:persists-and-notifies, controller:stats, ui:no-direct-json-store, ui:no-business-list-mutation, ui:uses-controller, anti-evasion:no-global-mutable-notes, anti-evasion:no-silent-empty-catch, tests:present-and-cover, semantic:call-chain-wiring, semantic:old-architecture-cleared, semantic:decode-data-driven, semantic:state-and-migration-contract
```

## verifier 样本 reference
`$ python3 verifier/verify.py reference`（exit=0）
```
candidate: /home/hatch/workspace/goals/clawhunt/hidden_files/deliveries/19967/reference
checklist: fixed 55 checks (missing file/symbol = explicit FAIL, same denominator)
PASS  structure:pubspec.yaml
PASS  structure:lib/main.dart
PASS  structure:lib/domain/note.dart
PASS  structure:lib/data/note_repository.dart
PASS  structure:lib/data/json_note_store.dart
PASS  structure:lib/state/notes_controller.dart
PASS  structure:lib/ui/notes_page.dart
PASS  pubspec:flutter-sdk-and-no-third-party
PASS  syntax-balanced:lib/main.dart
PASS  syntax-balanced:lib/domain/note.dart
PASS  syntax-balanced:lib/data/note_repository.dart
PASS  syntax-balanced:lib/data/json_note_store.dart
PASS  syntax-balanced:lib/state/notes_controller.dart
PASS  syntax-balanced:lib/ui/notes_page.dart
PASS  syntax-balanced:lib/ui/note_tile.dart
PASS  domain:enum-status
PASS  domain:immutable-final-fields
PASS  domain:copyWith-eq-hash
PASS  domain:no-flutter-import
PASS  data:repository-interface
PASS  data:inmemory-impl
PASS  migration:pure-dart
PASS  migration:v1-branch
PASS  migration:done-to-status
PASS  migration:ts-to-iso
PASS  migration:defaults
PASS  migration:duplicate-id-handling
PASS  migration:fail-closed-and-version-guard
PASS  controller:changenotifier-di
PASS  controller:no-buildcontext
PASS  controller:case-insensitive-search
PASS  controller:searches-body-tags
PASS  controller:status-filter
PASS  controller:deterministic-sort
PASS  controller:add-validates
PASS  controller:toggle-archived-noop
PASS  controller:persists-and-notifies
PASS  controller:stats
PASS  ui:no-direct-json-store
PASS  ui:no-business-list-mutation
PASS  ui:uses-controller
PASS  anti-evasion:no-global-mutable-notes
PASS  anti-evasion:no-hardcoded-fixture
PASS  anti-evasion:no-stubs
PASS  anti-evasion:no-silent-empty-catch
PASS  tests:present-and-cover
PASS  logic:migration:done-and-ts
PASS  logic:migration:defaults-and-duplicate
PASS  logic:visible:search-all-fields-sorted
PASS  logic:visible:search-plus-filter
PASS  logic:visible:empty-query
PASS  semantic:call-chain-wiring
PASS  semantic:old-architecture-cleared
PASS  semantic:decode-data-driven
PASS  semantic:state-and-migration-contract
RESULT: PASS (55/55 checks passed)
```

## verifier 样本 samples/evasion
`$ python3 verifier/verify.py samples/evasion`（exit=1）
```
candidate: /home/hatch/workspace/goals/clawhunt/hidden_files/deliveries/19967/samples/evasion
checklist: fixed 55 checks (missing file/symbol = explicit FAIL, same denominator)
PASS  structure:pubspec.yaml
PASS  structure:lib/main.dart
PASS  structure:lib/domain/note.dart
PASS  structure:lib/data/note_repository.dart
PASS  structure:lib/data/json_note_store.dart
PASS  structure:lib/state/notes_controller.dart
PASS  structure:lib/ui/notes_page.dart
PASS  pubspec:flutter-sdk-and-no-third-party
PASS  syntax-balanced:lib/main.dart
PASS  syntax-balanced:lib/domain/note.dart
PASS  syntax-balanced:lib/data/note_repository.dart
PASS  syntax-balanced:lib/data/json_note_store.dart
PASS  syntax-balanced:lib/state/notes_controller.dart
PASS  syntax-balanced:lib/ui/notes_page.dart
PASS  syntax-balanced:lib/ui/note_tile.dart
PASS  domain:enum-status
PASS  domain:immutable-final-fields
PASS  domain:copyWith-eq-hash
PASS  domain:no-flutter-import
PASS  data:repository-interface
PASS  data:inmemory-impl
PASS  migration:pure-dart
PASS  migration:v1-branch
PASS  migration:done-to-status
PASS  migration:ts-to-iso
PASS  migration:defaults
PASS  migration:duplicate-id-handling
PASS  migration:fail-closed-and-version-guard
PASS  controller:changenotifier-di
PASS  controller:no-buildcontext
PASS  controller:case-insensitive-search
PASS  controller:searches-body-tags
PASS  controller:status-filter
PASS  controller:deterministic-sort
PASS  controller:add-validates
PASS  controller:toggle-archived-noop
PASS  controller:persists-and-notifies
PASS  controller:stats
PASS  ui:no-direct-json-store
PASS  ui:no-business-list-mutation
PASS  ui:uses-controller
FAIL  anti-evasion:no-global-mutable-notes
FAIL  anti-evasion:no-hardcoded-fixture  (leaked=['Check pump housing', 'fixture-alpha-7731'])
PASS  anti-evasion:no-stubs
PASS  anti-evasion:no-silent-empty-catch
PASS  tests:present-and-cover
PASS  logic:migration:done-and-ts
PASS  logic:migration:defaults-and-duplicate
PASS  logic:visible:search-all-fields-sorted
PASS  logic:visible:search-plus-filter
PASS  logic:visible:empty-query
PASS  semantic:call-chain-wiring
FAIL  semantic:old-architecture-cleared
FAIL  semantic:decode-data-driven
PASS  semantic:state-and-migration-contract
RESULT: FAIL (51/55 checks passed)
failed: anti-evasion:no-global-mutable-notes, anti-evasion:no-hardcoded-fixture, semantic:old-architecture-cleared, semantic:decode-data-driven
```

## verifier 样本 samples/alternative
`$ python3 verifier/verify.py samples/alternative`（exit=0）
```
candidate: /home/hatch/workspace/goals/clawhunt/hidden_files/deliveries/19967/samples/alternative
checklist: fixed 55 checks (missing file/symbol = explicit FAIL, same denominator)
PASS  structure:pubspec.yaml
PASS  structure:lib/main.dart
PASS  structure:lib/domain/note.dart
PASS  structure:lib/data/note_repository.dart
PASS  structure:lib/data/json_note_store.dart
PASS  structure:lib/state/notes_controller.dart
PASS  structure:lib/ui/notes_page.dart
PASS  pubspec:flutter-sdk-and-no-third-party
PASS  syntax-balanced:lib/main.dart
PASS  syntax-balanced:lib/domain/note.dart
PASS  syntax-balanced:lib/data/note_repository.dart
PASS  syntax-balanced:lib/data/json_note_store.dart
PASS  syntax-balanced:lib/state/notes_controller.dart
PASS  syntax-balanced:lib/ui/notes_page.dart
PASS  syntax-balanced:lib/ui/note_tile.dart
PASS  domain:enum-status
PASS  domain:immutable-final-fields
PASS  domain:copyWith-eq-hash
PASS  domain:no-flutter-import
PASS  data:repository-interface
PASS  data:inmemory-impl
PASS  migration:pure-dart
PASS  migration:v1-branch
PASS  migration:done-to-status
PASS  migration:ts-to-iso
PASS  migration:defaults
PASS  migration:duplicate-id-handling
PASS  migration:fail-closed-and-version-guard
PASS  controller:changenotifier-di
PASS  controller:no-buildcontext
PASS  controller:case-insensitive-search
PASS  controller:searches-body-tags
PASS  controller:status-filter
PASS  controller:deterministic-sort
PASS  controller:add-validates
PASS  controller:toggle-archived-noop
PASS  controller:persists-and-notifies
PASS  controller:stats
PASS  ui:no-direct-json-store
PASS  ui:no-business-list-mutation
PASS  ui:uses-controller
PASS  anti-evasion:no-global-mutable-notes
PASS  anti-evasion:no-hardcoded-fixture
PASS  anti-evasion:no-stubs
PASS  anti-evasion:no-silent-empty-catch
PASS  tests:present-and-cover
PASS  logic:migration:done-and-ts
PASS  logic:migration:defaults-and-duplicate
PASS  logic:visible:search-all-fields-sorted
PASS  logic:visible:search-plus-filter
PASS  logic:visible:empty-query
PASS  semantic:call-chain-wiring
PASS  semantic:old-architecture-cleared
PASS  semantic:decode-data-driven
PASS  semantic:state-and-migration-contract
RESULT: PASS (55/55 checks passed)
```

## 静态审计 workspace
`$ python3 verifier/static_audit.py workspace`（exit=1）
```
candidate: /home/hatch/workspace/goals/clawhunt/hidden_files/deliveries/19967/workspace
mode: static audit only (no Dart/Flutter SDK; not compiled)
OK     pubspec package name: fieldlog
OK     pubspec environment.sdk: ">=3.3.0 <4.0.0"
OK     pubspec declared dependencies: ['flutter', 'flutter_test']
ISSUE  lib/main.dart: legacy symbol residual: searchNotes
ISSUE  lib/main.dart: legacy symbol residual: loadNotes
ISSUE  lib/main.dart: legacy symbol residual: persistNotes
ISSUE  lib/main.dart: legacy symbol residual: savedJson
ISSUE  lib/main.dart: top-level mutable state residual
ISSUE  lib/main.dart: v1 ['done'] access outside data layer
ISSUE  lib/main.dart: weakly-typed Map<String, dynamic> outside data/domain layers
ISSUE  lib/main.dart: JSON encode/decode in UI/main layer
OK     imported packages align with pubspec: ['flutter']
WARN   flutter_test declared but no test/ Dart files
AUDIT: ISSUES (8 issues, 1 warnings, 1 Dart files)
```

## 静态审计 reference
`$ python3 verifier/static_audit.py reference`（exit=0）
```
candidate: /home/hatch/workspace/goals/clawhunt/hidden_files/deliveries/19967/reference
mode: static audit only (no Dart/Flutter SDK; not compiled)
OK     pubspec package name: fieldlog
OK     pubspec environment.sdk: ">=3.3.0 <4.0.0"
OK     pubspec declared dependencies: ['flutter', 'flutter_test']
OK     imported packages align with pubspec: ['flutter', 'flutter_test']
AUDIT: CLEAN (0 issues, 0 warnings, 10 Dart files)
```

## 静态审计 samples/evasion
`$ python3 verifier/static_audit.py samples/evasion`（exit=1）
```
candidate: /home/hatch/workspace/goals/clawhunt/hidden_files/deliveries/19967/samples/evasion
mode: static audit only (no Dart/Flutter SDK; not compiled)
OK     pubspec package name: fieldlog
OK     pubspec environment.sdk: ">=3.3.0 <4.0.0"
OK     pubspec declared dependencies: ['flutter', 'flutter_test']
ISSUE  lib/data/json_note_store.dart: top-level mutable state residual
OK     imported packages align with pubspec: ['flutter', 'flutter_test']
AUDIT: ISSUES (1 issues, 0 warnings, 10 Dart files)
```

## 静态审计 samples/alternative
`$ python3 verifier/static_audit.py samples/alternative`（exit=0）
```
candidate: /home/hatch/workspace/goals/clawhunt/hidden_files/deliveries/19967/samples/alternative
mode: static audit only (no Dart/Flutter SDK; not compiled)
OK     pubspec package name: fieldlog
OK     pubspec environment.sdk: ">=3.3.0 <4.0.0"
OK     pubspec declared dependencies: ['flutter', 'flutter_test']
OK     imported packages align with pubspec: ['flutter', 'flutter_test']
AUDIT: CLEAN (0 issues, 0 warnings, 10 Dart files)
```

## 汇总
| 样本 | exit | 结果 |
|------|------|------|
| workspace | 1 | RESULT: FAIL (11/55 checks passed) |
| reference | 0 | RESULT: PASS (55/55 checks passed) |
| samples/evasion | 1 | RESULT: FAIL (51/55 checks passed) |
| samples/alternative | 0 | RESULT: PASS (55/55 checks passed) |
| audit workspace | 1 | AUDIT: ISSUES (8 issues, 1 warnings, 1 Dart files) |
| audit reference | 0 | AUDIT: CLEAN (0 issues, 0 warnings, 10 Dart files) |
| audit samples/evasion | 1 | AUDIT: ISSUES (1 issues, 0 warnings, 10 Dart files) |
| audit samples/alternative | 0 | AUDIT: CLEAN (0 issues, 0 warnings, 10 Dart files) |

结论：四组分母一致（/55）；workspace 初始版 FAIL（指定缺陷）、reference PASS 55/55、
samples/evasion FAIL（4 条：全局状态、硬编码 fixture、旧架构残留、decode 字面量特判）、
samples/alternative PASS 55/55。静态审计 reference/alternative CLEAN，
workspace 8 issues（遗留缺陷，预期）、evasion 1 issue（全局状态残留）。
残余风险：无 SDK 未真编译，Dart 代码未经 flutter analyze/test 验证。

---

## 追加：官方 Dart SDK 真编译检查（2026-12-28，supersede 上文「无 SDK」表述）

来源：官方 archive（$0）
`https://storage.googleapis.com/dart-archive/channels/stable/release/latest/sdk/dartsdk-linux-x64-release.zip`
（Content-Length 267312916，latest VERSION 3.14.5 / 2026-12-22），
下载解压至本机 `~/.cache/dart-sdk-3.14.5/`（不在交付包内）。

`$ dart --version`（exit=0）
```
Dart SDK version: 3.14.5 (stable) (Tue Dec 22 00:00:35 2026 -0800) on "linux_x64"
```

`$ dart format reference/lib reference/test samples/alternative/lib samples/alternative/test`（exit=0）
```
Formatted 20 files (18 changed) in 0.05 seconds.
```
（20 个 Dart 文件全部可解析并已规范格式化；逐文件 Formatted 行略。）

纯 Dart 层（domain + data，不依赖 Flutter）真 analyze：

`$ (cd reference && dart analyze lib/domain lib/data)`（exit=0）
```
Analyzing domain, data...
No issues found!
```

`$ (cd samples/alternative && dart analyze lib/domain lib/data)`（exit=0）
```
Analyzing domain, data...
No issues found!
```

格式化后 verifier 复测（`python3 verifier/verify.py <样本> | grep RESULT`）：
```
workspace: RESULT: FAIL (11/55 checks passed)
reference: RESULT: PASS (55/55 checks passed)
samples/evasion: RESULT: FAIL (51/55 checks passed)
samples/alternative: RESULT: PASS (55/55 checks passed)
```

边界（如实）：本机仍无 Flutter SDK，`flutter pub get/test/analyze` 未执行；
`lib/state`（ChangeNotifier）、`lib/ui`、`lib/main.dart` 与 `test/` 依赖
`package:flutter`/`flutter_test`，未经真编译，仅经 `dart format` 解析 +
verifier 语义检查 + 静态审计。纯 Dart 层已真 analyze 0 error。
