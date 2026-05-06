## Goal

扩充 `Database/db_init.py` 的日记初始化数据，并在目标库表不存在或结构不完整时，自动基于 `Database/schema.sql` 补齐 schema。

## Scope

- 修改 `Database/db_init.py`
- 更新 Codex 计划、状态、handoff 记录
- 验证脚本语法与本地执行结果

## Non-Goals

- 不修改前端或后端业务接口
- 不引入独立迁移框架
- 不主动清空现有数据库

## Current Facts And Constraints

- 当前 `ensure_schema` 只执行 `CREATE DATABASE` 与 `CREATE TABLE`，不会处理 trigger，也不会识别旧表缺列。
- `schema.sql` 使用了 `DELIMITER $$`，现有按 `;` 切分的逻辑不能正确执行 trigger 定义。
- `TravelNote` / `SpotReview` 的文本字段必须通过 Huffman 编码后写入。
- 仓库工作区是脏树，本次只改当前任务相关文件。

## Execution Phases

1. 为 `schema.sql` 增加可执行解析与 schema 完整性检查。
2. 在缺表、缺列、缺 trigger 时自动执行 schema 补齐逻辑。
3. 扩充游记种子数据，增加更多 `TravelNote` 与 `SpotReview`。
4. 运行脚本验证，并记录结果。

## Verification Checklist

- `python -m compileall Database\\db_init.py`
- `python Database\\db_init.py`

## Handoff Notes

- schema 自动补齐优先做到非破坏式：缺表直接建表，缺 trigger 直接重建，缺列按 `schema.sql` 中的列定义补齐。
- 如果后续 `schema.sql` 再新增列，优先复用同一套解析逻辑，不要回退到手写列白名单。
