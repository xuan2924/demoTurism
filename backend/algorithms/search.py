from typing import Dict, List, Tuple, Set
import math
from collections import defaultdict, Counter
import re

class PostingEntry:
    """倒排索引条目"""
    def __init__(self, diary_id: int, title: str, content_snippet: str, position: int = 0):
        self.diary_id = diary_id
        self.title = title
        self.content_snippet = content_snippet
        self.position = position
        self.tf = 0  # 词频

class InvertedIndex:
    """全文检索倒排索引"""
    def __init__(self):
        self.index: Dict[str, List[PostingEntry]] = defaultdict(list)
        self.document_count = 0
        self.document_lengths: Dict[int, int] = {}
        self.document_frequencies: Dict[int, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self.avg_document_length = 0.0
    
    def add_document(self, doc_id: int, title: str, content: str):
        """
        添加文档到索引
        
        参数：
            doc_id: 文档ID（通常是diary_id）
            title: 文档标题
            content: 文档内容
        """
        # 合并标题和内容进行索引，标题权重更高
        full_text = f"{title} {title} {content}"  # 标题出现两次以增加权重
        words = self._tokenize(full_text)
        
        # 记录文档长度
        self.document_lengths[doc_id] = len(words)
        self.document_count += 1
        
        # 更新平均文档长度
        total_length = sum(self.document_lengths.values())
        self.avg_document_length = total_length / self.document_count if self.document_count else 0
        
        # 为每个词添加倒排索引条目
        word_frequencies = Counter(words)
        for word, freq in word_frequencies.items():
            # 记录词频
            self.document_frequencies[doc_id][word] = freq
            
            # 创建倒排索引条目
            posting = PostingEntry(
                diary_id=doc_id,
                title=title,
                content_snippet=content[:100] + "..." if len(content) > 100 else content,
                position=0
            )
            posting.tf = freq
            self.index[word].append(posting)
    
    def _tokenize(self, text: str) -> List[str]:
        """
        文本分词（简单分词实现）
        
        实际生产环境可使用jieba等中文分词库
        """
        # 转换为小写并去除特殊字符
        text = text.lower()
        # 使用正则表达式提取单词和中文
        words = re.findall(r'\b\w+\b|[\u4e00-\u9fff]+', text)
        return words
    
    def search(self, query: str, top_k: int = 10) -> List[Tuple[int, str, float]]:
        """
        全文检索
        
        参数：
            query: 查询字符串
            top_k: 返回前K个结果
        
        返回：
            [(diary_id, title, score), ...] 按相关性排序
        """
        query_words = self._tokenize(query)
        if not query_words:
            return []
        
        # 计算每个文档的得分（使用TF-IDF）
        document_scores = defaultdict(float)
        
        for word in query_words:
            if word not in self.index:
                continue
            
            # 计算IDF（逆文档频率）
            posting_list = self.index[word]
            idf = math.log(self.document_count / len(posting_list)) if posting_list else 0
            
            # 对每个包含该词的文档累加得分
            for posting in posting_list:
                # TF（词频）
                tf = posting.tf / (self.document_lengths[posting.diary_id] + 1)
                # TF-IDF得分
                score = tf * idf
                document_scores[posting.diary_id] += score
        
        # 排序并返回前K个结果
        sorted_results = sorted(
            document_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:top_k]
        
        # 构建返回结果
        results = []
        for doc_id, score in sorted_results:
            # 找到该文档的标题
            title = None
            for word in query_words:
                if word in self.index:
                    for posting in self.index[word]:
                        if posting.diary_id == doc_id:
                            title = posting.title
                            break
                    if title:
                        break
            
            if title:
                results.append((doc_id, title, score))
        
        return results
    
    def search_phrase(self, phrase: str, top_k: int = 10) -> List[Tuple[int, str, float]]:
        """
        短语搜索（精确匹配）
        
        参数：
            phrase: 短语（需要连续出现）
            top_k: 返回前K个结果
        
        返回：
            [(diary_id, title, score), ...]
        """
        # 这里简化实现，实际应该查找连续的词
        return self.search(phrase, top_k)
    
    def get_document_count(self) -> int:
        """获取索引中的文档数量"""
        return self.document_count
    
    def get_vocabulary_size(self) -> int:
        """获取词汇表大小"""
        return len(self.index)

class HeatRanking:
    """基于热度的排序"""
    
    @staticmethod
    def rank_by_heat(
        items: List[Tuple[int, str, float, int]],  # (id, title, relevance_score, heat)
        heat_weight: float = 0.3,
        relevance_weight: float = 0.7,
        top_k: int = 10
    ) -> List[Tuple[int, str, float]]:
        """
        综合热度和相关性重新排序
        
        参数：
            items: [(id, title, relevance_score, heat), ...]
            heat_weight: 热度权重（0-1）
            relevance_weight: 相关性权重（0-1）
            top_k: 返回前K个结果
        
        返回：
            [(id, title, combined_score), ...] 按综合得分排序
        """
        if not items:
            return []
        
        # 归一化热度和相关性得分
        max_heat = max(item[3] for item in items) if items else 1
        max_relevance = max(item[2] for item in items) if items else 1
        
        # 计算综合得分
        results = []
        for item_id, title, relevance_score, heat in items:
            normalized_heat = heat / max_heat if max_heat > 0 else 0
            normalized_relevance = relevance_score / max_relevance if max_relevance > 0 else 0
            
            combined_score = (
                heat_weight * normalized_heat +
                relevance_weight * normalized_relevance
            )
            results.append((item_id, title, combined_score))
        
        # 排序并返回前K个
        results.sort(key=lambda x: x[2], reverse=True)
        return results[:top_k]

def search_diaries_by_content(
    inverted_index: InvertedIndex,
    query: str,
    diary_heat_scores: Dict[int, int],
    top_k: int = 10,
    use_heat: bool = True
) -> List[Tuple[int, str, float]]:
    """
    搜索日记内容
    
    参数：
        inverted_index: 倒排索引对象
        query: 查询字符串
        diary_heat_scores: {diary_id: heat_score}
        top_k: 返回前K个
        use_heat: 是否考虑热度权重
    
    返回：
        [(diary_id, title, score), ...]
    """
    # 获取相关性搜索结果
    search_results = inverted_index.search(query, top_k * 2)  # 多取一些用于热度重排
    
    if not use_heat:
        return search_results[:top_k]
    
    # 添加热度信息
    items_with_heat = [
        (doc_id, title, score, diary_heat_scores.get(doc_id, 0))
        for doc_id, title, score in search_results
    ]
    
    # 使用热度和相关性综合排序
    final_results = HeatRanking.rank_by_heat(
        items_with_heat,
        heat_weight=0.3,
        relevance_weight=0.7,
        top_k=top_k
    )
    
    return final_results
    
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
