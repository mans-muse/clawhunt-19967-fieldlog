# 任务：FieldLog 巡检记录 — 单体到分层架构的重构迁移

## 背景
FieldLog 是现场巡检记录 App。遗留实现（`workspace/lib/main.dart`，单文件）：
全局可变列表 `var notes` 存 `Map<String,dynamic>`，状态用布尔 `done` 表示，
JSON v1 持久化内联在 UI 里，搜索大小写敏感，解析失败被静默吞掉返回空列表
（数据丢失风险），所有业务逻辑挤在 `setState` 里、无法单测。

## 目标（重构迁移，保留既有行为）
迁移到分层架构，公共 API 契约如下（文件名与符号名须保留，内部实现自由）：
- `lib/domain/note.dart`：`enum NoteStatus { open, done, archived }`；
  不可变 `Note`（final 字段、`copyWith`、`==`/`hashCode`、字段
  id/title/body/status/createdAt/updatedAt/tags）。
- `lib/data/note_repository.dart`：抽象 `NoteRepository`（load/save）
  + `InMemoryNoteRepository`。
- `lib/data/json_note_store.dart`：`JsonNoteStore.encode/decode` 与
  `migrateV1toV2`，纯 Dart（不 import Flutter）。
- `lib/state/notes_controller.dart`：`NotesController extends ChangeNotifier`，
  构造注入 `NoteRepository`，不依赖 `BuildContext`。
- `lib/ui/`：页面只通过 controller 读写，不直接访问 JSON/store，
  不在 UI 里增删业务列表。

## 行为规格（回归基线，迁移后必须保持/达成）
1. 列表按 `updatedAt` 降序，同刻按 `id` 升序（确定性排序）。
2. 搜索匹配 title/body/tags，大小写不敏感；空查询返回全部（受状态过滤约束）。
3. 状态过滤：all / open / done / archived。
4. 新增：title 去空白，空 title 抛 `ArgumentError`；新记录 status=open。
5. toggleDone：open<->done 互换并更新 updatedAt；archived 不变（no-op）。
6. archiveNote：任意状态 -> archived。每次变更后经 repository 持久化并
   `notifyListeners()`。stats 给出各状态计数。

## 数据迁移规则（v1 -> v2）
v1：`{"notes":[{"id":"n1","title":"...","done":true,"ts":1700000000000}]}`
v2：`{"version":2,"notes":[{"id","title","body","status","createdAt","updatedAt","tags"}]}`
- `done:true -> status:"done"`，`done:false/缺失 -> "open"`。
- `ts`（epoch 毫秒）-> createdAt 与 updatedAt（ISO8601 UTC）；缺失 ts -> epoch 0。
- 缺失 title -> "Untitled"；缺失 id -> "migrated-<下标>"；body 默认 ""，tags 默认 []。
- 重复 id：保留首个，后续依次加后缀 "-2"、"-3"。
- v2 数据原样读入；未知 status 字符串 -> open（向前兼容）。
- 损坏 JSON、notes 非列表、未知 version：抛 `FormatException`（fail-closed，
  严禁静默返回空列表吞数据）。

## 初始 workspace 的已知缺陷（故意保留，须在迁移中消除）
| # | 缺陷 | 位置 |
|---|------|------|
| D1 | 全局可变 `var notes` + Map 弱类型 | workspace/lib/main.dart |
| D2 | 状态用 bool done，无法表达 archived | 同上 |
| D3 | 搜索大小写敏感 | 同上 searchNotes |
| D4 | 解析失败 catch 后返回 [] 静默丢数据 | 同上 loadNotes |
| D5 | JSON 持久化内联 UI、无 repository 抽象 | 同上 |
| D6 | 无 v2 schema、无迁移路径 | 同上 |

## 验收
运行 `python3 verifier/verify.py <候选目录>`：固定 55 项清单（缺文件/缺符号
为显式 FAIL，分母不漂移），结构、不可变模型、迁移映射、fail-closed、
controller 行为要素、UI 分层、反规避（硬编码 fixture/全局状态/桩实现）、
独立逻辑 fixture 与 4 条语义硬检查（跨文件调用链、旧架构零残留、decode
数据驱动无字面量特判、状态流/迁移契约）全部通过才 PASS。不同内部实现只要
满足公共 API 与行为规格同样 PASS（见 samples/alternative）。另有
`verifier/static_audit.py` 做无 SDK 静态审计（import/export 路径、package
声明、括号引号、旧引用残留、pubspec 依赖对齐），不替代真编译。
