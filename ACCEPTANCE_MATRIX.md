# 验收映射（19967）
1. 「一道完整的「Flutter 移动端·重构迁移」题：任务说明、初始 workspace、
   参考解、verifier 齐全」-> task.md / workspace/ / reference/ / verifier/。
2. 「环境能独立启动并稳定复现」-> verifier 仅 Python3 标准库，四样本命令
   见 README；退出码确定；EVIDENCE.md 为真实运行输出。
3. 「verifier 由工程师独立设计复核，覆盖功能与回归，含正确性检查，
   适用时含性能/交互」-> verifier/verify.py：结构/模型/迁移/fail-closed/
   controller 行为/UI 分层/反规避 + 4 条语义硬检查（调用链/旧架构清除/
   decode 数据驱动/状态迁移契约，固定 55 项清单）+ 独立 Python 逻辑复算 fixture
   （迁移、搜索、过滤、排序、统计）；参考解另带 flutter test（迁移/控制器/
   widget 交互）。性能：verifier 对排序确定性与搜索复杂度要素做静态检查，
   本题规模下无性能瓶颈项，交互由 widget_test 覆盖。
4. 「不完整实现与规避测试不通过；不同正确实现均通过」-> workspace FAIL、
   samples/evasion FAIL、reference PASS、samples/alternative PASS（EVIDENCE.md）。
5. 「附来源与授权说明」-> SOURCE.md + LICENSE（原创，MIT）。
