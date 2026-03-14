"""
DashScope Web Search Agent
使用阿里云 DashScope 的联网搜索功能

需要安装: pip install dashscope
"""

from __future__ import annotations

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

from .base import BaseAgent, AgentConfig


class SearchResult(BaseModel):
    """搜索结果数据模型"""
    title: str = Field(description="搜索结果标题")
    url: str = Field(description="搜索结果链接")
    content: str = Field(description="搜索结果摘要内容")


class DashScopeSearchOutput(BaseModel):
    """DashScope 搜索输出结构"""
    answer: str = Field(description="基于搜索结果的回答")
    search_results: List[SearchResult] = Field(default_factory=list, description="搜索结果的详细信息列表")


class DashScopeSearchAgent(BaseAgent[DashScopeSearchOutput]):
    """
    DashScope 联网搜索 Agent
    
    使用阿里云 DashScope 的 enable_search 功能进行实时网络搜索。
    适合在中国大陆使用，无需 VPN。
    
    Usage Example:
        # 基本用法
        agent = DashScopeSearchAgent(api_key="your-dashscope-api-key")
        result = agent.run("最新的人工智能新闻")
        print(result.answer)
        
        # 获取搜索结果详情
        for item in result.search_results:
            print(f"- {item.title}: {item.url}")
    
    Args:
        api_key: DashScope API Key，从 https://bailian.console.aliyun.com 获取
        model: 模型名称，默认使用 qwen-plus
        temperature: 温度参数
        max_tokens: 最大生成 token 数
        freshness_days: 搜索结果新鲜度（天数）
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "qwen-plus",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        freshness_days: int = 7,
    ):
        self.api_key = api_key
        self.model_name = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.freshness_days = freshness_days
        
        super().__init__(AgentConfig(
            name="DashScopeSearchAgent",
            role="web_searcher",
            goal="Search the web for current information and provide accurate answers using DashScope",
            backstory="I am an expert at finding the most relevant and up-to-date information from the internet using Alibaba Cloud's DashScope service.",
            temperature=temperature,
        ))
    
    def _ensure_dashscope(self):
        """确保 dashscope 库已安装"""
        try:
            import dashscope
            return dashscope
        except ImportError:
            raise ImportError(
                "DashScope search requires the 'dashscope' package. "
                "Install it with: pip install dashscope"
            )
    
    def run(self, query: str) -> DashScopeSearchOutput:
        """
        执行联网搜索
        
        Args:
            query: 搜索查询语句
        
        Returns:
            DashScopeSearchOutput 包含回答和搜索结果详情
        """
        dashscope = self._ensure_dashscope()
        
        if self.api_key:
            dashscope.api_key = self.api_key
        
        # 构建系统提示词，要求返回结构化数据
        system_prompt = """You are a helpful assistant with web search capability.
Please search the web for the user's query and provide accurate, up-to-date information.

Your response should be in JSON format with the following structure:
{
    "answer": "Your comprehensive answer based on search results (within 500 characters)",
    "search_results": [
        {
            "title": "Source title",
            "url": "Source URL",
            "content": "Brief summary of the content"
        }
    ]
}

Ensure your answer is factual and based on search results."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ]
        
        try:
            # 调用 DashScope API，启用联网搜索
            response = dashscope.Generation.call(
                model=self.model_name,
                messages=messages,
                enable_search=True,
                search_options={
                    "freshness": self.freshness_days,
                    "enable_search_extension": True,
                },
                result_format="message",
                response_format={"type": "json_object"},
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            
            if response.status_code == 200:
                # 解析响应
                content = response.output.choices[0].message.content
                import json
                data = json.loads(content)
                
                # 构建搜索结果列表
                search_results = []
                for item in data.get("search_results", []):
                    search_results.append(SearchResult(
                        title=item.get("title", "Unknown"),
                        url=item.get("url", ""),
                        content=item.get("content", "")[:200],
                    ))
                
                # 如果没有搜索结果，创建一个简单的结果
                if not search_results:
                    search_results.append(SearchResult(
                        title="DashScope Search Result",
                        url="",
                        content=data.get("answer", "")[:200],
                    ))
                
                return DashScopeSearchOutput(
                    answer=data.get("answer", ""),
                    search_results=search_results,
                )
            else:
                # API 调用失败
                error_msg = f"DashScope API error: {response.status_code}"
                if hasattr(response, 'message'):
                    error_msg += f" - {response.message}"
                print(f"[DashScopeSearch] {error_msg}")
                
                return DashScopeSearchOutput(
                    answer=f"搜索失败: {error_msg}",
                    search_results=[],
                )
                
        except Exception as e:
            print(f"[DashScopeSearch] Error: {e}")
            return DashScopeSearchOutput(
                answer=f"搜索出错: {str(e)}",
                search_results=[],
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


class SimpleDashScopeSearchAgent:
    """
    简化版 DashScope 搜索 Agent（非继承 BaseAgent）
    
    提供最直接的使用方式，适合快速集成
    
    Usage:
        agent = SimpleDashScopeSearchAgent(api_key="your-api-key")
        answer = agent.search("最新科技新闻")
        print(answer)
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "qwen-plus",
        temperature: float = 0.7,
        freshness_days: int = 7,
    ):
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.freshness_days = freshness_days
    
    def _ensure_dashscope(self):
        """确保 dashscope 库已安装"""
        try:
            import dashscope
            return dashscope
        except ImportError:
            raise ImportError(
                "DashScope search requires the 'dashscope' package. "
                "Install it with: pip install dashscope"
            )
    
    def search(self, query: str) -> str:
        """执行搜索并返回结果"""
        dashscope = self._ensure_dashscope()
        
        if self.api_key:
            dashscope.api_key = self.api_key
        
        try:
            response = dashscope.Generation.call(
                model=self.model,
                messages=[{"role": "user", "content": query}],
                enable_search=True,
                search_options={"freshness": self.freshness_days},
                result_format="message",
                temperature=self.temperature,
            )
            
            if response.status_code == 200:
                return response.output.choices[0].message.content
            else:
                return f"搜索失败: {response.status_code}"
                
        except Exception as e:
            return f"搜索出错: {str(e)}"


# ==================== 便捷函数 ====================

def dashscope_search(
    query: str,
    api_key: Optional[str] = None,
    model: str = "qwen-plus",
    freshness_days: int = 7,
) -> str:
    """
    便捷函数：快速执行 DashScope 联网搜索
    
    Args:
        query: 搜索查询
        api_key: DashScope API Key
        model: 模型名称
        freshness_days: 搜索结果新鲜度（天数）
    
    Returns:
        搜索结果文本
    
    Example:
        >>> answer = dashscope_search("今天北京的天气", api_key="sk-xxx")
        >>> print(answer)
    """
    agent = SimpleDashScopeSearchAgent(
        api_key=api_key,
        model=model,
        freshness_days=freshness_days,
    )
    return agent.search(query)


def dashscope_search_with_sources(
    query: str,
    api_key: Optional[str] = None,
    model: str = "qwen-plus",
    freshness_days: int = 7,
) -> DashScopeSearchOutput:
    """
    便捷函数：执行 DashScope 搜索并返回详细结果（包含来源）
    
    Args:
        query: 搜索查询
        api_key: DashScope API Key
        model: 模型名称
        freshness_days: 搜索结果新鲜度（天数）
    
    Returns:
        DashScopeSearchOutput 包含回答和搜索结果详情
    
    Example:
        >>> result = dashscope_search_with_sources("最新科技新闻", api_key="sk-xxx")
        >>> print(result.answer)
        >>> for item in result.search_results:
        ...     print(f"- {item.title}: {item.url}")
    """
    agent = DashScopeSearchAgent(
        api_key=api_key,
        model=model,
        freshness_days=freshness_days,
    )
    return agent.run(query)
