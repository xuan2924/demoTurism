# Huffman Configuration

本目录保存游记文本压缩所需的静态哈夫曼配置。

## 文件

- `huffman_table.json`：常见汉字、英文字母、数字、空白符和标点的静态哈夫曼码表

## 码表格式

`huffman_table.json` 使用 JSON，包含以下字段：

- `version`：码表版本，当前为 `1`
- `symbolCount`：码表中的字符数量
- `codes`：字符到哈夫曼 bit 串的映射

说明：

- JSON 中的中文字符可能以 Unicode 转义形式出现，例如 `\u65c5`
- 运行时会先把转义恢复为真实字符，再用于编码和解码
- 码表只覆盖“常见字符”
- 如果一段文本中出现任意未收录字符，整段文本直接回退为 UTF-8 二进制存储

## 二进制信封格式

`TravelNote.intro`、`TravelNote.outro` 和 `SpotReview.content` 在数据库中统一存储为一个二进制信封：

1. `version`：1 字节
2. `encoding_type`：1 字节
3. `char_count`：4 字节，大端序
4. `bit_length`：4 字节，大端序
5. `payload`：正文负载

`encoding_type` 取值：

- `0`：哈夫曼编码
- `1`：UTF-8 fallback

说明：

- 哈夫曼模式下，`payload` 是 bit 流按字节打包后的结果，`bit_length` 表示有效 bit 数
- UTF-8 fallback 模式下，`payload` 是原始 UTF-8 字节，`bit_length` 固定写 `0`
- 解码时只依赖本地码表和信封头，不依赖额外数据库字段
