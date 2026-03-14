"""
Agents module
Contains all Agent implementations
"""

from .base import BaseAgent, AgentConfig
from .web_search_agent import WebSearchAgent, SimpleWebSearchAgent, WebSearchOutput, web_search
from .dashscope_search_agent import (
    DashScopeSearchAgent, 
    SimpleDashScopeSearchAgent, 
    DashScopeSearchOutput,
    dashscope_search,
    dashscope_search_with_sources,
)

__all__ = [
    # Base classes
    "BaseAgent", 
    "AgentConfig",
    # OpenAI Web Search
    "WebSearchAgent",
    "SimpleWebSearchAgent", 
    "WebSearchOutput",
    "web_search",
    # DashScope Web Search
    "DashScopeSearchAgent",
    "SimpleDashScopeSearchAgent",
    "DashScopeSearchOutput",
    "dashscope_search",
    "dashscope_search_with_sources",
]
