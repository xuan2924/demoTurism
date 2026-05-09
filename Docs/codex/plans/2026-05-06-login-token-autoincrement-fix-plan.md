# Login Token Auto Increment Fix Plan

## Goal

修复登录时报“数据库操作失败”的问题，根因是 `Token.id` 在当前数据库里缺失 `AUTO_INCREMENT`，导致创建登录 token 时插入失败。

## Scope

- 修复当前数据库 `Token.id` 列定义。
- 更新 `Database/db_init.py`，在 schema 自检时自动补齐缺失的 `AUTO_INCREMENT` 主键定义。
- 验证登录接口恢复正常。

## Non-Goals

- 不改动登录接口入参或响应结构。
- 不重构认证模型。
- 不修改前端登录页面逻辑。

## Current Facts And Constraints

- `Backend/crud/users.py:create_token()` 依赖数据库为 `Token.id` 自动分配主键。
- `Database/schema.sql` 中 `Token.id` 已正确定义为 `BIGINT NOT NULL AUTO_INCREMENT`。
- 当前实际数据库 `SHOW CREATE TABLE token` 显示 `id bigint NOT NULL`，缺少自增属性。
- 后端 500 已复现，底层异常为 `OperationalError(1364, \"Field 'id' doesn't have a default value\")`。

## Execution Phases

### Phase 1

- 扩展 `Database/db_init.py` 的 schema 修复逻辑，检测并修复 `User`、`TravelNote`、`SpotReview`、`Token` 的 `id` 自增主键属性。

### Phase 2

- 运行 `db_init.py` 修正当前数据库结构并重载种子数据。

### Phase 3

- 验证登录接口不再返回 500。

## Verification Checklist

- `SHOW CREATE TABLE token` 中 `id` 包含 `AUTO_INCREMENT`。
- `python Database/db_init.py` 可顺利跑完。
- `POST /api/auth/login` 使用种子用户可返回 200。

## Handoff Notes

- 这是历史 schema 漏洞，不是登录业务代码错误。
- 如果后续还有其他旧库实例，同样需要跑一遍修复后的 `db_init.py`。
