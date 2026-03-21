from typing import Dict, Tuple, List
from collections import Counter
import heapq
import json

class HuffmanNode:
    """哈夫曼树节点"""
    def __init__(self, char=None, freq=0, left=None, right=None):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right
    
    def __lt__(self, other):
        return self.freq < other.freq

def build_huffman_tree(text: str) -> HuffmanNode:
    """构建哈夫曼树"""
    if not text:
        return None
    
    # 统计字符频率
    frequency = Counter(text)
    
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

def build_encoding_table(root: HuffmanNode) -> Dict[str, str]:
    """构建编码表"""
    encoding_table = {}
    
    def traverse(node: HuffmanNode, code: str):
        if node is None:
            return
        
        if node.char is not None:
            encoding_table[node.char] = code
            return
        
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
