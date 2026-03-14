"""
Web Search Agent using OpenAI's web_search tool via LangChain
使用 OpenAI web_search 工具进行网络搜索的 Agent
"""

from __future__ import annotations

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

from langchain_openai import ChatOpenAI

from .base import BaseAgent, AgentConfig


class SearchResult(BaseModel):
    """搜索结果数据模型"""
    title: str = Field(description="搜索结果标题")
    url: str = Field(description="搜索结果链接")
    content: str = Field(description="搜索结果摘要内容")


class WebSearchOutput(BaseModel):
    """Web Search Agent 输出结构"""
    answer: str = Field(description="基于搜索结果的回答")
    search_results: List[SearchResult] = Field(default_factory=list, description="搜索结果的详细信息列表")


class WebSearchAgent(BaseAgent[WebSearchOutput]):
    """
    Web Search Agent - 使用 OpenAI web_search 工具进行网络搜索
    
    基于 LangChain 的 ChatOpenAI 绑定 web_search 工具，支持实时网络搜索。
    
    Usage Example:
        # 基本用法
        agent = WebSearchAgent()
        result = agent.run("What was a positive news story from today?")
        print(result.answer)
        
        # 获取搜索结果详情
        for item in result.search_results:
            print(f"- {item.title}: {item.url}")
    
    Args:
        model: 模型名称，默认使用 gpt-4o-search-preview 或其他支持搜索的模型
        temperature: 温度参数
        max_tokens: 最大生成 token 数
        base_url: API 基础 URL（可选）
        api_key: API 密钥（可选）
    """
    
    def __init__(
        self,
        model: str = "gpt-4o-search-preview",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        self.model_name = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.base_url = base_url
        self.api_key = api_key
        
        super().__init__(AgentConfig(
            name="WebSearchAgent",
            role="web_searcher",
            goal="Search the web for current information and provide accurate answers",
            backstory="I am an expert at finding the most relevant and up-to-date information from the internet.",
            temperature=temperature,
        ))
    
    def _create_model(self) -> ChatOpenAI:
        """创建绑定了 web_search 工具的 ChatOpenAI 模型"""
        # 构建模型参数
        model_kwargs: Dict[str, Any] = {
            "model": self.model_name,
            "temperature": self.temperature,
        }
        
        if self.max_tokens:
            model_kwargs["max_tokens"] = self.max_tokens
        if self.base_url:
            model_kwargs["base_url"] = self.base_url
        if self.api_key:
            model_kwargs["api_key"] = self.api_key
            
        # 创建模型，启用 Responses API 以支持 web_search
        return ChatOpenAI(
            **model_kwargs,
            model_kwargs={"output_version": "responses/v1"}
        )
    
    def run(self, query: str) -> WebSearchOutput:
        """
        执行网络搜索
        
        Args:
            query: 搜索查询语句
        
        Returns:
            WebSearchOutput 包含回答和搜索结果详情
        """
        # 创建模型并绑定 web_search 工具
        model = self._create_model()
        tool = {"type": "web_search"}
        model_with_tools = model.bind_tools([tool])
        
        # 构建系统提示词
        system_prompt = self.get_system_prompt()
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ]
        
        # 调用模型（会自动触发 web_search 工具）
        response = model_with_tools.invoke(messages)
        
        # 提取回答内容
        answer = response.content if hasattr(response, 'content') else str(response)
        
        # 尝试从响应中提取搜索结果详情
        search_results: List[SearchResult] = []
        
        # 检查是否有工具调用结果或额外的搜索信息
        if hasattr(response, 'additional_kwargs') and response.additional_kwargs:
            # 尝试从 additional_kwargs 获取搜索引用
            citations = response.additional_kwargs.get('citations', [])
            for citation in citations:
                search_results.append(SearchResult(
                    title=citation.get('title', 'Unknown'),
                    url=citation.get('url', ''),
                    content=citation.get('content', ''),
                ))
        
        # 如果无法获取详细搜索结果，创建一个简单的结果
        if not search_results:
            search_results.append(SearchResult(
                title="Web Search Result",
                url="",
                content=answer[:500] if len(answer) > 500 else answer,
            ))
        
        return WebSearchOutput(
            answer=answer,
            search_results=search_results,
        )
    
    def search(self, query: str) -> str:
        """
        简化的搜索方法，只返回回答字符串
        
        Args:
            query: 搜索查询语句
        
        Returns:
            搜索结果的回答字符串
        """
        result = self.run(query)
        return result.answer


class SimpleWebSearchAgent:
    """
    简化版 Web Search Agent（非继承 BaseAgent）
    
    提供最直接的使用方式，适合快速集成
    
    Usage:
        agent = SimpleWebSearchAgent(api_key="your-api-key")
        answer = agent.search("最新科技新闻")
        print(answer)
    """
    
    def __init__(
        self,
        model: str = "gpt-4o-search-preview",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        temperature: float = 0.7,
    ):
        self.model_name = model
        self.api_key = api_key
        self.base_url = base_url
        self.temperature = temperature
    
    def search(self, query: str) -> str:
        """执行搜索并返回结果"""
        model_kwargs: Dict[str, Any] = {
            "model": self.model_name,
            "temperature": self.temperature,
        }
        
        if self.api_key:
            model_kwargs["api_key"] = self.api_key
        if self.base_url:
            model_kwargs["base_url"] = self.base_url
            
        model = ChatOpenAI(
            **model_kwargs,
            model_kwargs={"output_version": "responses/v1"}
        )
        
        tool = {"type": "web_search"}
        model_with_tools = model.bind_tools([tool])
        
        response = model_with_tools.invoke(query)
        return response.content if hasattr(response, 'content') else str(response)


# ==================== 便捷函数 ====================

def web_search(
    query: str,
    model: str = "gpt-4o-search-preview",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
) -> str:
    """
    便捷函数：快速执行网络搜索
    
    Args:
        query: 搜索查询
        model: 模型名称
        api_key: OpenAI API 密钥
        base_url: API 基础 URL
    
    Returns:
        搜索结果文本
    
    Example:
        >>> answer = web_search("What is the weather today in Beijing?")
        >>> print(answer)
    """
    agent = SimpleWebSearchAgent(
        model=model,
        api_key=api_key,
        base_url=base_url,
    )
    return agent.search(query)
