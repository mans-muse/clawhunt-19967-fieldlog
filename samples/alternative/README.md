# FieldLog（参考解）
分层：lib/domain（不可变模型）/ lib/data（repository + JSON v2 + v1 迁移）/
lib/state（NotesController）/ lib/ui（页面与组件）。
有 Flutter SDK 时：`flutter pub get && flutter test && flutter analyze && flutter run`。
无 SDK 时用根目录 verifier 做静态+逻辑验证。
