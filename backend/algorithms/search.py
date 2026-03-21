from typing import Dict, List, Tuple
import math
from collections import defaultdict, Counter

class PostingEntry:
    """倒排索引条目"""
    def __init__(self, diary_id: int, title: str, content_snippet: str):
        self.diary_id = diary_id
        self.title = title
        self.content_snippet = content_snippet

class InvertedIndex:
    """倒排索引"""
    def __init__(self):
        self.index: Dict[str, List[PostingEntry]] = defaultdict(list)
        self.document_count = 0
        self.document_lengths: Dict[int, int] = {}
        self.avg_document_length = 0.0
    
    def add_document(self, doc_id: int, title: str, content: str):
        """添加文档到索引"""
        # 合并标题和内容进行索引
        text = f"{title} {content}"
        words = self._tokenize(text)
        
        # 记录文档长度
        self.document_lengths[doc_id] = len(words)
        self.document_count += 1
        
        # 更新平均文档长度
        total_length = sum(self.document_lengths.values())
        self.avg_document_length = total_length / self.document_count
        
        # 为每个词添加倒排索引条目
        word_positions = Counter(words)
        for word, positions in word_positions.items():
            posting = PostingEntry(
                diary_id=doc_id,
                title=title,
                content_snippet=content[:100] + "..." if len(content) > 100 else content
            )
            self.index[word].append(posting)
    
    def _tokenize(self, text: str) -> List[str]:
        """文本分词"""
        # 简单的分词实现，实际应用中可以使用更复杂的分词算法
        import re
        words = re.findall(r'\b\w+\b', text.lower())
        return words
    
    def get_postings(self, word: str) -> List[PostingEntry]:
        """获取词的倒排列表"""
        return self.index.get(word, [])

def calculate_tf_idf(query: str, document: str, index: InvertedIndex) -> float:
    """计算TF-IDF分数"""
    query_words = index._tokenize(query)
    doc_words = index._tokenize(document)
    
    if not doc_words:
        return 0.0
    
    # 计算TF (Term Frequency)
    tf_scores = {}
    doc_word_count = Counter(doc_words)
    total_words = len(doc_words)
    
    for word in query_words:
        tf = doc_word_count.get(word, 0) / total_words
        tf_scores[word] = tf
    
    # 计算IDF (Inverse Document Frequency)
    idf_scores = {}
    for word in query_words:
        doc_count = len(index.get_postings(word))
        if doc_count > 0:
            idf = math.log(index.document_count / doc_count)
        else:
            idf = 0.0
        idf_scores[word] = idf
    
    # 计算TF-IDF总分
    score = 0.0
    for word in query_words:
        score += tf_scores.get(word, 0) * idf_scores.get(word, 0)
    
    return score

def calculate_bm25_score(query: str, document: str, index: InvertedIndex, 
                        k1: float = 1.2, b: float = 0.75) -> float:
    """计算BM25分数（改进的TF-IDF）"""
    query_words = index._tokenize(query)
    doc_words = index._tokenize(document)
    
    if not doc_words:
        return 0.0
    
    doc_length = len(doc_words)
    avg_doc_length = index.avg_document_length
    
    score = 0.0
    doc_word_count = Counter(doc_words)
    
    for word in query_words:
        # TF (词频)
        tf = doc_word_count.get(word, 0)
        
        # IDF
        doc_count = len(index.get_postings(word))
        if doc_count > 0:
            idf = math.log((index.document_count - doc_count + 0.5) / (doc_count + 0.5))
        else:
            idf = 0.0
        
        # BM25公式
        numerator = tf * (k1 + 1)
        denominator = tf + k1 * (1 - b + b * (doc_length / avg_doc_length))
        
        score += idf * (numerator / denominator)
    
    return score

def search_diaries(index: InvertedIndex, query: str, limit: int = 50) -> List[Dict]:
    """搜索日记"""
    query_words = index._tokenize(query)
    
    if not query_words:
        return []
    
    # 收集所有相关文档
    relevant_docs = {}
    
    for word in query_words:
        postings = index.get_postings(word)
        for posting in postings:
            doc_id = posting.diary_id
            
            if doc_id not in relevant_docs:
                relevant_docs[doc_id] = {
                    "diary_id": doc_id,
                    "title": posting.title,
                    "content_snippet": posting.content_snippet,
                    "score": 0.0,
                    "matching_words": []
                }
            
            relevant_docs[doc_id]["matching_words"].append(word)
    
    # 计算每个文档的相关性分数
    results = []
    for doc_id, doc_info in relevant_docs.items():
        # 构建文档文本用于计算分数
        document_text = f"{doc_info['title']} {doc_info['content_snippet']}"
        
        # 使用BM25算法计算分数
        score = calculate_bm25_score(query, document_text, index)
        doc_info["score"] = score
        
        if score > 0:
            results.append(doc_info)
    
    # 按分数排序
    results.sort(key=lambda x: x["score"], reverse=True)
    
    return results[:limit]

def create_snippet(content: str, query_words: List[str], max_length: int = 200) -> str:
    """创建包含查询词的内容摘要"""
    if len(content) <= max_length:
        return content
    
    query_words_lower = [word.lower() for word in query_words]
    words = content.split()
    
    # 找到包含查询词的片段
    best_start = 0
    best_score = 0
    
    for i in range(len(words)):
        score = 0
        for j in range(i, min(i + 50, len(words))):  # 检查50个词的窗口
            word_lower = words[j].lower()
            if word_lower in query_words_lower:
                score += 1
        
        if score > best_score:
            best_score = score
            best_start = i
    
    # 创建摘要
    end_idx = min(best_start + 30, len(words))
    snippet = " ".join(words[best_start:end_idx])
    
    if len(snippet) > max_length:
        snippet = snippet[:max_length-3] + "..."
    
    if best_start > 0:
        snippet = "..." + snippet
    
    return snippet
