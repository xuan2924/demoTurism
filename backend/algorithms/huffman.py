from typing import Dict, Tuple, List, Optional
from collections import Counter
import heapq
import json
import base64

class HuffmanNode:
    """哈夫曼树节点"""
    def __init__(self, char=None, freq=0, left=None, right=None):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right
    
    def __lt__(self, other):
        return self.freq < other.freq

def build_huffman_tree(text: str) -> Optional[HuffmanNode]:
    """
    构建哈夫曼树
    
    参数：
        text: 要压缩的文本
    
    返回：
        哈夫曼树根节点，如果文本为空则返回None
    """
    if not text:
        return None
    
    # 统计字符频率
    frequency = Counter(text)
    
    if len(frequency) == 1:
        # 特殊情况：只有一个字符
        return HuffmanNode(char=list(frequency.keys())[0], freq=frequency[list(frequency.keys())[0]])
    
    # 创建叶子节点
    heap = []
    for char, freq in frequency.items():
        heapq.heappush(heap, HuffmanNode(char=char, freq=freq))
    
    # 构建哈夫曼树
    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = HuffmanNode(freq=left.freq + right.freq, left=left, right=right)
        heapq.heappush(heap, merged)
    
    return heap[0] if heap else None

def build_encoding_table(root: Optional[HuffmanNode]) -> Dict[str, str]:
    """
    构建编码表
    
    参数：
        root: 哈夫曼树根节点
    
    返回：
        {字符: 二进制码, ...}
    """
    if root is None:
        return {}
    
    encoding_table = {}
    
    def traverse(node: HuffmanNode, code: str):
        if node is None:
            return
        
        if node.char is not None:
            # 叶子节点
            encoding_table[node.char] = code if code else "0"
            return
        
        # 非叶子节点
        if node.left:
            traverse(node.left, code + "0")
        if node.right:
            traverse(node.right, code + "1")
    
    # 特殊情况：只有一个字符
    if root.char is not None:
        encoding_table[root.char] = "0"
    else:
        traverse(root, "")
    
    return encoding_table

def build_decoding_table(encoding_table: Dict[str, str]) -> Dict[str, str]:
    """
    构建解码表（反向映射）
    
    参数：
        encoding_table: 编码表
    
    返回：
        {二进制码: 字符, ...}
    """
    return {v: k for k, v in encoding_table.items()}

def compress(text: str) -> Tuple[str, Dict[str, str]]:
    """
    哈夫曼压缩
    
    参数：
        text: 原始文本
    
    返回：
        (压缩后的二进制字符串, 编码表)
    """
    if not text:
        return "", {}
    
    # 构建哈夫曼树和编码表
    root = build_huffman_tree(text)
    encoding_table = build_encoding_table(root)
    
    # 按编码表将文本编码为二进制字符串
    binary_str = "".join(encoding_table[char] for char in text)
    
    return binary_str, encoding_table

def decompress(binary_str: str, encoding_table: Dict[str, str]) -> str:
    """
    哈夫曼解压
    
    参数：
        binary_str: 压缩后的二进制字符串
        encoding_table: 编码表
    
    返回：
        原始文本
    """
    if not binary_str:
        return ""
    
    # 构建解码表
    decoding_table = build_decoding_table(encoding_table)
    
    # 从左到右扫描二进制字符串，找到匹配的编码
    result = []
    current_code = ""
    
    for bit in binary_str:
        current_code += bit
        if current_code in decoding_table:
            result.append(decoding_table[current_code])
            current_code = ""
    
    return "".join(result)

def compress_to_bytes(text: str) -> Tuple[bytes, Dict[str, str]]:
    """
    压缩为字节数组（用于存储）
    
    参数：
        text: 原始文本
    
    返回：
        (压缩后的字节, 编码表)
    """
    binary_str, encoding_table = compress(text)
    
    # 将二进制字符串转换为字节
    # 首先将二进制字符串分组为8位
    padded_binary = binary_str.ljust((len(binary_str) + 7) // 8 * 8, "0")
    
    # 转换为字节
    byte_array = bytearray()
    for i in range(0, len(padded_binary), 8):
        byte = int(padded_binary[i:i+8], 2)
        byte_array.append(byte)
    
    return bytes(byte_array), encoding_table

def decompress_from_bytes(data: bytes, encoding_table: Dict[str, str]) -> str:
    """
    从字节数组解压
    
    参数：
        data: 压缩后的字节
        encoding_table: 编码表
    
    返回：
        原始文本
    """
    # 将字节转换为二进制字符串
    binary_str = "".join(format(byte, "08b") for byte in data)
    
    # 解码
    return decompress(binary_str, encoding_table)

def get_compression_ratio(original_text: str) -> float:
    """
    计算压缩率
    
    参数：
        original_text: 原始文本
    
    返回：
        压缩率（0-100%）
    """
    if not original_text:
        return 0.0
    
    binary_str, _ = compress(original_text)
    original_bytes = len(original_text.encode("utf-8"))
    compressed_bytes = len(binary_str) // 8 + (1 if len(binary_str) % 8 else 0)
    
    return (1 - compressed_bytes / original_bytes) * 100
        
        traverse(node.left, code + "0")
        traverse(node.right, code + "1")
    
    traverse(root, "")
    return encoding_table

def compress_text(text: str) -> Tuple[str, Dict[str, str]]:
    """哈夫曼压缩文本"""
    if not text:
        return "", {}
    
    # 构建哈夫曼树和编码表
    root = build_huffman_tree(text)
    encoding_table = build_encoding_table(root)
    
    # 编码文本
    encoded_text = ""
    for char in text:
        encoded_text += encoding_table[char]
    
    return encoded_text, encoding_table

def decompress_text(encoded_data: str, encoding_table: Dict[str, str]) -> str:
    """哈夫曼解压文本"""
    if not encoded_data or not encoding_table:
        return ""
    
    # 构建解码表
    decoding_table = {code: char for char, code in encoding_table.items()}
    
    # 解码文本
    decoded_text = ""
    current_code = ""
    
    for bit in encoded_data:
        current_code += bit
        if current_code in decoding_table:
            decoded_text += decoding_table[current_code]
            current_code = ""
    
    return decoded_text

def compress_with_json(text: str) -> Tuple[str, Dict[str, str]]:
    """使用JSON格式存储压缩数据，便于数据库存储"""
    encoded_data, encoding_table = compress_text(text)
    
    # 将编码表转换为可序列化的格式
    serializable_table = {}
    for char, code in encoding_table.items():
        # 处理特殊字符
        key = char
        if char == '"':
            key = '\\"'
        elif char == '\\':
            key = '\\\\'
        elif char == '\n':
            key = '\\n'
        elif char == '\t':
            key = '\\t'
        elif char == '\r':
            key = '\\r'
        
        serializable_table[key] = code
    
    return encoded_data, serializable_table

def decompress_from_json(encoded_data: str, encoding_table: Dict[str, str]) -> str:
    """从JSON格式解压缩数据"""
    if not encoded_data or not encoding_table:
        return ""
    
    # 恢复编码表
    restored_table = {}
    for key, code in encoding_table.items():
        # 恢复特殊字符
        if key == '\\"':
            char = '"'
        elif key == '\\\\':
            char = '\\'
        elif key == '\\n':
            char = '\n'
        elif key == '\\t':
            char = '\t'
        elif key == '\\r':
            char = '\r'
        else:
            char = key
        
        restored_table[char] = code
    
    return decompress_text(encoded_data, restored_table)

# 为了兼容性，提供简化的接口
def compress(text: str) -> Tuple[str, Dict[str, str]]:
    """压缩文本（简化接口）"""
    return compress_with_json(text)

def decompress(data: str, table: Dict[str, str]) -> str:
    """解压文本（简化接口）"""
    return decompress_from_json(data, table)
