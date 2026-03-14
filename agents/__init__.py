"""
Agents module

Note: Main Agent classes are now defined in workflow_ai_news.py
Import from there:
  from workflow_ai_news import AINewsSearchAgent, CompanySearchAgent

Or use WorkflowManager directly:
  from workflow_ai_news import WorkflowManager
"""

from .base import BaseAgent, AgentConfig
from .web_search_agent import WebSearchAgent, SimpleWebSearchAgent, WebSearchOutput, web_search

__all__ = [
    "BaseAgent", 
    "AgentConfig",
    "WebSearchAgent",
    "SimpleWebSearchAgent", 
    "WebSearchOutput",
    "web_search",
]
