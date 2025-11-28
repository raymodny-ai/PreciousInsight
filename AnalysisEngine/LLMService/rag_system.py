"""
RAG (Retrieval-Augmented Generation) 系统
使用ChromaDB向量数据库增强LLM上下文
"""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import hashlib
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class RAGSystem:
    """RAG检索增强生成系统"""
    
    def __init__(self, persist_directory: str = "data/chromadb"):
        """
        初始化RAG系统
        
        Args:
            persist_directory: ChromaDB持久化目录
        """
        try:
            self.client = chromadb.PersistentClient(
                path=persist_directory,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            self.enabled = True
            logger.info(f"ChromaDB initialized at {persist_directory}")
        except Exception as e:
            logger.warning(f"ChromaDB initialization failed: {e}. RAG disabled.")
            self.client = None
            self.enabled = False
        
        # 创建或获取集合
        if self.enabled:
            self._init_collections()
    
    def _init_collections(self):
        """初始化文档集合"""
        try:
            # 历史报告集合
            self.reports_collection = self.client.get_or_create_collection(
                name="historical_reports",
                metadata={"description": "Historical analysis reports"}
            )
            
            # 新闻文章集合
            self.news_collection = self.client.get_or_create_collection(
                name="news_articles",
                metadata={"description": "News articles and summaries"}
            )
            
            # 市场知识库集合
            self.knowledge_collection = self.client.get_or_create_collection(
                name="market_knowledge",
                metadata={"description": "Market knowledge base"}
            )
            
            logger.info("ChromaDB collections initialized")
        except Exception as e:
            logger.error(f"Failed to initialize collections: {e}")
            self.enabled = False
    
    def add_report(self, report_id: str, content: str, metadata: Optional[Dict] = None):
        """
        添加历史报告到向量库
        
        Args:
            report_id: 报告ID
            content: 报告内容
            metadata: 元数据（日期、类型等）
        """
        if not self.enabled:
            return
        
        try:
            metadata = metadata or {}
            metadata['timestamp'] = metadata.get('timestamp', datetime.now().isoformat())
            metadata['type'] = 'report'
            
            self.reports_collection.add(
                documents=[content],
                metadatas=[metadata],
                ids=[report_id]
            )
            
            logger.info(f"Added report {report_id} to vector DB")
        except Exception as e:
            logger.error(f"Failed to add report: {e}")
    
    def add_news(self, news_url: str, title: str, content: str, metadata: Optional[Dict] = None):
        """
        添加新闻文章到向量库
        
        Args:
            news_url: 新闻URL（用作ID）
            title: 标题
            content: 内容
            metadata: 元数据
        """
        if not self.enabled:
            return
        
        try:
            # 使用URL哈希作为ID
            news_id = hashlib.md5(news_url.encode()).hexdigest()
            
            # 合并标题和内容
            full_text = f"{title}\n\n{content}"
            
            metadata = metadata or {}
            metadata['url'] = news_url
            metadata['title'] = title
            metadata['timestamp'] = metadata.get('timestamp', datetime.now().isoformat())
            metadata['type'] = 'news'
            
            self.news_collection.add(
                documents=[full_text],
                metadatas=[metadata],
                ids=[news_id]
            )
            
            logger.debug(f"Added news article to vector DB")
        except Exception as e:
            logger.error(f"Failed to add news: {e}")
    
    def add_knowledge(self, topic: str, content: str, metadata: Optional[Dict] = None):
        """
        添加知识条目到知识库
        
        Args:
            topic: 主题/标题
            content: 内容
            metadata: 元数据
        """
        if not self.enabled:
            return
        
        try:
            # 使用主题哈希作为ID
            knowledge_id = hashlib.md5(topic.encode()).hexdigest()
            
            metadata = metadata or {}
            metadata['topic'] = topic
            metadata['timestamp'] = metadata.get('timestamp', datetime.now().isoformat())
            metadata['type'] = 'knowledge'
            
            self.knowledge_collection.add(
                documents=[content],
                metadatas=[metadata],
                ids=[knowledge_id]
            )
            
            logger.info(f"Added knowledge: {topic}")
        except Exception as e:
            logger.error(f"Failed to add knowledge: {e}")
    
    def search_reports(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        搜索相关历史报告
        
        Args:
            query: 搜索查询
            n_results: 返回结果数
        
        Returns:
            相关报告列表
        """
        if not self.enabled:
            return []
        
        try:
            results = self.reports_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            documents = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    documents.append({
                        'content': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results['distances'] else 0
                    })
            
            return documents
        except Exception as e:
            logger.error(f"Failed to search reports: {e}")
            return []
    
    def search_news(self, query: str, n_results: int = 10) -> List[Dict]:
        """搜索相关新闻"""
        if not self.enabled:
            return []
        
        try:
            results = self.news_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            documents = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    documents.append({
                        'content': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results['distances'] else 0
                    })
            
            return documents
        except Exception as e:
            logger.error(f"Failed to search news: {e}")
            return []
    
    def search_knowledge(self, query: str, n_results: int = 3) -> List[Dict]:
        """搜索知识库"""
        if not self.enabled:
            return []
        
        try:
            results = self.knowledge_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            documents = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    documents.append({
                        'content': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results['distances'] else 0
                    })
            
            return documents
        except Exception as e:
            logger.error(f"Failed to search knowledge: {e}")
            return []
    
    def build_context(self, query: str, max_reports: int = 3, max_news: int = 5) -> str:
        """
        为查询构建增强上下文
        
        Args:
            query: 用户查询
            max_reports: 最大报告数
            max_news: 最大新闻数
        
        Returns:
            增强上下文字符串
        """
        if not self.enabled:
            return ""
        
        context_parts = []
        
        # 搜索相关报告
        reports = self.search_reports(query, n_results=max_reports)
        if reports:
            context_parts.append("## 相关历史报告")
            for i, report in enumerate(reports, 1):
                date = report['metadata'].get('timestamp', 'Unknown')
                context_parts.append(f"\n### 报告 {i} ({date})")
                context_parts.append(report['content'][:500])  # 限制长度
        
        # 搜索相关新闻
        news = self.search_news(query, n_results=max_news)
        if news:
            context_parts.append("\n## 相关新闻")
            for i, article in enumerate(news, 1):
                title = article['metadata'].get('title', 'Untitled')
                context_parts.append(f"\n### {i}. {title}")
                context_parts.append(article['content'][:300])  # 限制长度
        
        # 搜索知识库
        knowledge = self.search_knowledge(query, n_results=2)
        if knowledge:
            context_parts.append("\n## 相关知识")
            for item in knowledge:
                topic = item['metadata'].get('topic', 'Unknown')
                context_parts.append(f"\n**{topic}**: {item['content'][:200]}")
        
        return "\n".join(context_parts)
    
    def get_stats(self) -> Dict:
        """获取向量库统计"""
        if not self.enabled:
            return {"enabled": False}
        
        try:
            return {
                "enabled": True,
                "reports_count": self.reports_collection.count(),
                "news_count": self.news_collection.count(),
                "knowledge_count": self.knowledge_collection.count()
            }
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {"enabled": True, "error": str(e)}

# 全局RAG系统实例
_rag_system = None

def get_rag_system() -> RAGSystem:
    """获取RAG系统单例"""
    global _rag_system
    if _rag_system is None:
        _rag_system = RAGSystem()
    return _rag_system
