## Goal

为 `Database/db_init.py` 增加新增表的初始化种子数据，覆盖 `TravelNote`、`SpotReview`、`Token`，并为游记封面和点评图片补充可直接访问的网络图片链接。

## Scope

- 只修改数据库初始化脚本与 Codex 工作记录文件。
- 为新增表设计一组可重复执行的幂等初始化数据。
- 保持与现有 Huffman 文本存储、外键、触发器和唯一约束兼容。

## Non-Goals

- 不改动 `schema.sql`。
- 不新增下载图片到本地的逻辑。
- 不调整前后端接口或展示逻辑。

## Current Facts And Constraints

- `Database/db_init.py` 当前只初始化 `Navigation` 与 `User`。
- `TravelNote.intro`、`TravelNote.outro`、`SpotReview.content` 必须走 Huffman 二进制编码。
- `SpotReview` 的插入会触发 `Navigation` 评分聚合更新。
- 工作区已有大量未提交改动，本次不能覆盖无关文件。
- 用户要求图片“从网上找”，因此种子数据应使用外部可访问图片 URL。

## Execution Phases

1. 梳理新增表约束与现有初始化入口。
2. 选定可复用的游记种子数据结构与图片来源。
3. 在 `db_init.py` 中补充旅行笔记、景点评价、测试 token 的幂等导入逻辑。
4. 运行最小验证，确认脚本语法与核心编码逻辑正常。

## Verification Checklist

- `python -m compileall Database\\db_init.py`
- 执行一个最小编码/构造检查，确认新增种子数据可被 Python 正常加载。
- 如本机数据库可用，再运行一次 `python Database\\db_init.py`。

## Handoff Notes

- 图片来源优先使用 Wikimedia Commons 的 `Special:FilePath` 直链，便于稳定访问。
- 如果数据库本机不可用，至少完成静态语法验证并记录未执行项。
