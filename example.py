"""
Base Agent usage examples
Demonstrates how to use the workflow framework and Agent base class

Run with:
    python example.py

Please configure your API settings in config.py before running
"""

import sys
import os

# Ensure project modules can be imported
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from pydantic import BaseModel, Field
from typing import List

import config
from schemas import AgentConfig, WorkflowDefinition, WorkflowStep
from agents.base import BaseAgent
from agents.web_search_agent import WebSearchAgent, web_search
from agents.dashscope_search_agent import (
    DashScopeSearchAgent, 
    dashscope_search,
    dashscope_search_with_sources,
)
from workflow import WorkflowEngine, SimpleWorkflow, run_two_agent_workflow


# ==================== Define Output Schema ====================

class TextAnalysisOutput(BaseModel):
    """Text analysis output"""
    summary: str = Field(description="Text summary")
    keywords: List[str] = Field(description="List of keywords")
    sentiment: str = Field(description="Sentiment: positive/negative/neutral")


class ContentGenerationOutput(BaseModel):
    """Content generation output"""
    title: str = Field(description="Generated title")
    content: str = Field(description="Generated content")
    suggestions: List[str] = Field(description="Improvement suggestions")


# ==================== Define Agents ====================

class TextAnalysisAgent(BaseAgent[TextAnalysisOutput]):
    """Text analysis Agent - analyzes input text for summary, keywords and sentiment"""
    
    def __init__(self):
        super().__init__(AgentConfig(
            name="text_analyzer",
            role="Text Analysis Expert",
            goal="Deeply analyze text content and extract key information",
            backstory="You are a professional text analyst, skilled at extracting valuable information from text",
            temperature=0.3,
            use_json_mode=True,
            json_schema=TextAnalysisOutput,
        ))
    
    def run(self, text: str) -> TextAnalysisOutput:
        """
        Analyze text
        
        Args:
            text: Text to analyze
        
        Returns:
            Analysis result
        """
        system_prompt = self.get_system_prompt()
        
        user_content = f"Please analyze the following text:\n\n{text}\n\nPlease provide summary, keywords and sentiment."
        
        result = self._call_llm_with_schema(
            schema=TextAnalysisOutput,
            system_prompt=system_prompt,
            user_content=user_content,
        )
        
        return result or TextAnalysisOutput(
            summary="",
            keywords=[],
            sentiment="neutral",
        )


class ContentGenerationAgent(BaseAgent[ContentGenerationOutput]):
    """Content generation Agent - generates new content based on analysis results"""
    
    def __init__(self):
        super().__init__(AgentConfig(
            name="content_generator",
            role="Content Creation Expert",
            goal="Create high-quality content",
            backstory="You are a senior content creator, skilled at creating engaging content based on key points",
            temperature=0.7,
            use_json_mode=True,
            json_schema=ContentGenerationOutput,
        ))
    
    def run(
        self,
        summary: str,
        keywords: List[str],
        sentiment: str,
        target_length: str = "medium"
    ) -> ContentGenerationOutput:
        """
        Generate content
        
        Args:
            summary: Text summary
            keywords: Keywords
            sentiment: Sentiment
            target_length: Target length (short/medium/long)
        
        Returns:
            Generation result
        """
        system_prompt = self.get_system_prompt()
        
        user_content = f"""Based on the following analysis results, please create an article of {target_length} length:

Summary: {summary}
Keywords: {', '.join(keywords)}
Sentiment: {sentiment}

Please create an attractive title and content, and provide improvement suggestions."""
        
        result = self._call_llm_with_schema(
            schema=ContentGenerationOutput,
            system_prompt=system_prompt,
            user_content=user_content,
        )
        
        return result or ContentGenerationOutput(
            title="",
            content="",
            suggestions=[],
        )


class ReviewAgent(BaseAgent[BaseModel]):
    """Review Agent - reviews generated content"""
    
    class ReviewOutput(BaseModel):
        passed: bool = Field(description="Whether review passed")
        score: int = Field(description="Quality score 1-100")
        feedback: str = Field(description="Review feedback")
        improvements: List[str] = Field(description="Areas needing improvement")
    
    def __init__(self):
        super().__init__(AgentConfig(
            name="content_reviewer",
            role="Content Review Expert",
            goal="Ensure content quality and compliance",
            backstory="You are a strict content reviewer who carefully checks every detail",
            temperature=0.2,
            use_json_mode=True,
            json_schema=self.ReviewOutput,
        ))
    
    def run(self, title: str, content: str) -> ReviewOutput:
        """Review content"""
        system_prompt = self.get_system_prompt()
        
        user_content = f"""Please review the following content:

Title: {title}

Content:
{content}

Please evaluate quality, compliance, and provide score and improvement suggestions."""
        
        result = self._call_llm_with_schema(
            schema=self.ReviewOutput,
            system_prompt=system_prompt,
            user_content=user_content,
        )
        
        return result or self.ReviewOutput(
            passed=False,
            score=0,
            feedback="Review failed",
            improvements=[],
        )


# ==================== Example 1: Use Agent Directly ====================

def example_direct_agent():
    """Example: Use single Agent directly"""
    print("\n" + "=" * 60)
    print("Example 1: Use single Agent directly")
    print("=" * 60)
    
    # Create Agent
    agent = TextAnalysisAgent()
    
    # Execute
    sample_text = """
    Artificial intelligence is profoundly changing our way of life. From smartphone assistants to autonomous vehicles,
    AI technology has permeated every aspect of daily life. It not only improves work efficiency but also brings
    revolutionary changes to healthcare, education and other fields.
    """
    
    print(f"\nInput text: {sample_text[:100]}...")
    print("\nStarting analysis...")
    
    result = agent.run(text=sample_text)
    
    print(f"\n📊 Analysis result:")
    print(f"   Summary: {result.summary}")
    print(f"   Keywords: {', '.join(result.keywords)}")
    print(f"   Sentiment: {result.sentiment}")
    
    return result


# ==================== Example 2: Use SimpleWorkflow ====================

def example_simple_workflow():
    """Example: Use SimpleWorkflow to quickly create workflow"""
    print("\n" + "=" * 60)
    print("Example 2: Use SimpleWorkflow")
    print("=" * 60)
    
    # Create simple workflow
    workflow = SimpleWorkflow(name="Text Analysis Generation Pipeline")
    workflow.add_step(
        TextAnalysisAgent,
        inputs={"text": "input_text"},
        name="analyzer"
    ).add_step(
        ContentGenerationAgent,
        inputs={
            "summary": "results.analyzer.result.summary",
            "keywords": "results.analyzer.result.keywords",
            "sentiment": "results.analyzer.result.sentiment",
        },
        name="generator"
    )
    
    # Execute
    input_text = """
    Sustainable development is an important issue facing the world today. Climate change, resource scarcity, environmental pollution
    and other problems are becoming increasingly severe, requiring global joint efforts. Green energy, circular economy, and ecological protection
    are key paths to achieving sustainable development.
    """
    
    print(f"\nInput text: {input_text[:100]}...")
    print("\nExecuting workflow (Analysis -> Generation)...")
    
    context = workflow.run(input_text=input_text)
    
    # Output results
    analyzer_ctx = context.get_agent_result("analyzer")
    generator_ctx = context.get_agent_result("generator")
    
    if analyzer_ctx and analyzer_ctx.status.value == "success":
        result = analyzer_ctx.outputs.get("result")
        if result:
            print(f"\n📊 Analysis result:")
            print(f"   Summary: {result.summary}")
            print(f"   Keywords: {', '.join(result.keywords)}")
    
    if generator_ctx and generator_ctx.status.value == "success":
        result = generator_ctx.outputs.get("result")
        if result:
            print(f"\n✍️  Generation result:")
            print(f"   Title: {result.title}")
            print(f"   Content: {result.content[:200]}...")
            print(f"   Suggestions: {', '.join(result.suggestions[:3])}")
    
    return context


# ==================== Example 3: Use WebSearchAgent ====================

def example_web_search():
    """Example: Use WebSearchAgent for web search"""
    print("\n" + "=" * 60)
    print("Example 3: Web Search Agent")
    print("=" * 60)
    
    # Method 1: Use WebSearchAgent class directly
    print("\n--- Method 1: WebSearchAgent Class ---")
    agent = WebSearchAgent(
        model=config.WEB_SEARCH_MODEL,
        api_key=config.LLM_API_KEY,
        base_url=config.LLM_BASE_URL,
    )
    
    query = "What are the latest developments in artificial intelligence?"
    print(f"\nSearch query: {query}")
    print("Searching...")
    
    result = agent.run(query)
    
    print(f"\n🔍 Search result:")
    print(f"   Answer: {result.answer[:300]}...")
    print(f"\n   Sources:")
    for item in result.search_results[:3]:
        print(f"   - {item.title}: {item.url}")
    
    # Method 2: Use simple search function
    print("\n--- Method 2: Simple Search Function ---")
    simple_query = "Weather in Beijing today"
    print(f"\nSearch query: {simple_query}")
    
    answer = web_search(
        query=simple_query,
        api_key=config.LLM_API_KEY,
        base_url=config.LLM_BASE_URL,
    )
    print(f"   Answer: {answer[:200]}...")
    
    return result


# ==================== Example 4: Use DashScopeSearchAgent (China-friendly) ====================

def example_dashscope_search():
    """Example: Use DashScopeSearchAgent for web search (works in China, no VPN needed)"""
    print("\n" + "=" * 60)
    print("Example 4: DashScope Web Search Agent (China-friendly)")
    print("=" * 60)
    
    # Check if DashScope API key is configured
    if not config.DASHSCOPE_API_KEY:
        print("\n⚠️  DASHSCOPE_API_KEY not configured in config.py")
        print("   Get your API key from: https://bailian.console.aliyun.com")
        print("   This example will be skipped.\n")
        return None
    
    # Method 1: Use DashScopeSearchAgent class directly
    print("\n--- Method 1: DashScopeSearchAgent Class ---")
    agent = DashScopeSearchAgent(
        api_key=config.DASHSCOPE_API_KEY,
        model=config.DASHSCOPE_MODEL,
        freshness_days=config.SEARCH_FRESHNESS_DAYS,
    )
    
    query = "中国最新的人工智能发展趋势"
    print(f"\nSearch query: {query}")
    print("Searching using DashScope (with web search enabled)...")
    
    result = agent.run(query)
    
    print(f"\n🔍 Search result:")
    print(f"   Answer: {result.answer[:300]}...")
    if result.search_results:
        print(f"\n   Sources:")
        for item in result.search_results[:3]:
            print(f"   - {item.title}: {item.url}")
    
    # Method 2: Use simple search function
    print("\n--- Method 2: Simple Search Function ---")
    simple_query = "今天北京天气怎么样"
    print(f"\nSearch query: {simple_query}")
    
    answer = dashscope_search(
        query=simple_query,
        api_key=config.DASHSCOPE_API_KEY,
        model=config.DASHSCOPE_MODEL,
    )
    print(f"   Answer: {answer[:200]}...")
    
    return result


# ==================== Example 5: Search + Analysis Workflow ====================

def example_search_analysis_workflow():
    """Example: Web search + Content analysis workflow"""
    print("\n" + "=" * 60)
    print("Example 4: Search + Analysis Workflow")
    print("=" * 60)
    
    # Define a workflow that searches for info then analyzes it
    class SearchAndAnalyzeWorkflow(WorkflowEngine):
        def __init__(self):
            super().__init__("search_analyze_workflow")
        
        def run(self, query: str) -> dict:
            # Step 1: Search for information
            print(f"\n[Step 1] Searching for: {query}")
            search_agent = WebSearchAgent(
                model=config.WEB_SEARCH_MODEL,
                api_key=config.LLM_API_KEY,
                base_url=config.LLM_BASE_URL,
            )
            search_result = search_agent.run(query)
            
            # Step 2: Analyze the search result
            print(f"\n[Step 2] Analyzing search result...")
            analysis_agent = TextAnalysisAgent()
            analysis_result = analysis_agent.run(text=search_result.answer)
            
            return {
                "search_answer": search_result.answer,
                "analysis": analysis_result,
            }
    
    # Execute workflow
    workflow = SearchAndAnalyzeWorkflow()
    query = "Latest trends in renewable energy 2025"
    
    print(f"\nWorkflow query: {query}")
    result = workflow.run(query=query)
    
    print(f"\n📊 Final Results:")
    print(f"   Search Summary: {result['analysis'].summary}")
    print(f"   Keywords: {', '.join(result['analysis'].keywords)}")
    print(f"   Sentiment: {result['analysis'].sentiment}")
    
    return result


# ==================== Example 5: Use Two-Agent Workflow ====================

def example_two_agent_workflow():
    """Example: Use run_two_agent_workflow helper"""
    print("\n" + "=" * 60)
    print("Example 5: Two-Agent Coordination Workflow")
    print("=" * 60)
    
    # Create agents
    analyzer = TextAnalysisAgent()
    reviewer = ReviewAgent()
    
    # Input for analyzer
    text = """
    The rapid advancement of renewable energy technology is transforming the global energy landscape.
    Solar and wind power are becoming increasingly cost-competitive with fossil fuels.
    This shift is crucial for addressing climate change and achieving sustainable development goals.
    """
    
    print(f"\nInput text: {text[:100]}...")
    print("\nExecuting Two-Agent workflow (Analyze -> Review)...")
    
    # Run two-agent workflow
    ctx1, ctx2 = run_two_agent_workflow(
        agent1=analyzer,
        agent2=reviewer,
        agent1_input={"text": text},
        agent2_input_mapping=lambda ctx: {
            "title": f"Analysis of renewable energy ({ctx.outputs.get('result', {}).sentiment})",
            "content": ctx.outputs.get('result', {}).summary,
        },
    )
    
    # Check results
    if ctx1 and ctx1.status.value == "success":
        result = ctx1.outputs.get("result")
        print(f"\n📊 Analysis result:")
        print(f"   Summary: {result.summary}")
        print(f"   Sentiment: {result.sentiment}")
    
    if ctx2 and ctx2.status.value == "success":
        result = ctx2.outputs.get("result")
        print(f"\n✅ Review result:")
        print(f"   Passed: {result.passed}")
        print(f"   Score: {result.score}/100")
    
    return ctx1, ctx2


# ==================== Main Function ====================

def main():
    """Main function - run all examples"""
    print("=" * 60)
    print("🤖 Base Agent Framework - Usage Examples")
    print("=" * 60)
    
    # Check configuration
    if not config.LLM_API_KEY or config.LLM_API_KEY == "your-llm-api-key-here":
        print("\n⚠️ Warning: Please configure LLM_API_KEY in config.py")
        print("   Currently using example mode, real API will not be called\n")
        print("   To run examples, set your API key in config.py:")
        print(f"   - LLM_API_KEY: Your OpenAI/Alibaba Cloud API key")
        print(f"   - LLM_BASE_URL: API base URL (if using Alibaba Cloud)")
        return 1
    
    try:
        # Run examples
        example_direct_agent()
        example_simple_workflow()
        example_web_search()
        example_dashscope_search()
        example_search_analysis_workflow()
        example_two_agent_workflow()
        
        print("\n" + "=" * 60)
        print("✅ All examples executed successfully!")
        print("=" * 60)
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Execution error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
