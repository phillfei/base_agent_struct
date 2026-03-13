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
from schemas import AgentConfig
from agents.base import BaseAgent
from workflow import WorkflowEngine, WorkflowDefinition, WorkflowStep, SimpleWorkflow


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
        
        result = self._call_structured(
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
        
        result = self._call_structured(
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
    
    def __init__(self):
        super().__init__(AgentConfig(
            name="content_reviewer",
            role="Content Review Expert",
            goal="Ensure content quality and compliance",
            backstory="You are a strict content reviewer who carefully checks every detail",
            temperature=0.2,
        ))
    
    class ReviewOutput(BaseModel):
        passed: bool = Field(description="Whether review passed")
        score: int = Field(description="Quality score 1-100")
        feedback: str = Field(description="Review feedback")
        improvements: List[str] = Field(description="Areas needing improvement")
    
    def run(self, title: str, content: str) -> ReviewOutput:
        """Review content"""
        system_prompt = self.get_system_prompt()
        
        user_content = f"""Please review the following content:

Title: {title}

Content:
{content}

Please evaluate quality, compliance, and provide score and improvement suggestions."""
        
        result = self._call_structured(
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


# ==================== Example 3: Use Full WorkflowDefinition ====================

def example_full_workflow():
    """Example: Use complete WorkflowDefinition to define workflow"""
    print("\n" + "=" * 60)
    print("Example 3: Use complete WorkflowDefinition")
    print("=" * 60)
    
    # Define workflow
    workflow_def = WorkflowDefinition(
        name="Complete Content Production Pipeline",
        description="Analysis -> Generation -> Review",
        steps=[
            WorkflowStep(
                name="analyze",
                agent_class=TextAnalysisAgent,
                inputs_mapping={"text": "input_text"},
                outputs_mapping={"result": "analysis_result"},
            ),
            WorkflowStep(
                name="generate",
                agent_class=ContentGenerationAgent,
                inputs_mapping={
                    "summary": "analysis_result.summary",
                    "keywords": "analysis_result.keywords",
                    "sentiment": "analysis_result.sentiment",
                },
                outputs_mapping={"result": "generated_content"},
            ),
            WorkflowStep(
                name="review",
                agent_class=ReviewAgent,
                inputs_mapping={
                    "title": "generated_content.title",
                    "content": "generated_content.content",
                },
                outputs_mapping={"result": "review_result"},
            ),
        ],
        on_error="stop",
    )
    
    # Create engine and execute
    engine = WorkflowEngine(workflow_def, use_crewai=False)
    
    input_text = """
    Digital transformation has become an inevitable trend for enterprise development. Cloud computing, big data, artificial intelligence and other technologies
    are reshaping business models. Successful digital transformation requires coordinated advancement of strategic planning, technology investment and organizational change.
    """
    
    print(f"\nInput text: {input_text[:100]}...")
    print("\nExecuting workflow (Analysis -> Generation -> Review)...")
    
    context = engine.run(input_text=input_text)
    
    # Output results
    review_ctx = context.get_agent_result("review")
    if review_ctx and review_ctx.status.value == "success":
        result = review_ctx.outputs.get("result")
        if result:
            print(f"\n✅ Review result:")
            print(f"   Passed: {result.passed}")
            print(f"   Score: {result.score}/100")
            print(f"   Feedback: {result.feedback}")
            if result.improvements:
                print(f"   Improvements: {', '.join(result.improvements[:3])}")
    
    return context


# ==================== Example 4: Use Conditional Execution ====================

def example_conditional_workflow():
    """Example: Use conditional execution"""
    print("\n" + "=" * 60)
    print("Example 4: Conditional workflow")
    print("=" * 60)
    
    # Define condition: only generate content when sentiment is positive
    def should_generate(ctx):
        analyze_ctx = ctx.get_agent_result("analyze")
        if analyze_ctx and analyze_ctx.outputs:
            result = analyze_ctx.outputs.get("result")
            if result:
                return result.sentiment == "positive"
        return False
    
    workflow_def = WorkflowDefinition(
        name="Conditional workflow",
        steps=[
            WorkflowStep(
                name="analyze",
                agent_class=TextAnalysisAgent,
                inputs_mapping={"text": "input_text"},
            ),
            WorkflowStep(
                name="generate",
                agent_class=ContentGenerationAgent,
                inputs_mapping={
                    "summary": "results.analyze.result.summary",
                    "keywords": "results.analyze.result.keywords",
                    "sentiment": "results.analyze.result.sentiment",
                },
                condition=should_generate,  # Conditional execution
            ),
        ],
    )
    
    engine = WorkflowEngine(workflow_def)
    
    # Positive sentiment text
    positive_text = """
    The power of technological innovation is amazing! New medical technologies are saving countless lives,
    clean energy is making the earth more beautiful, and artificial intelligence is helping people work more efficiently.
    The future is full of infinite possibilities!
    """
    
    print("\nPositive sentiment text:")
    context = engine.run(input_text=positive_text)
    
    generate_ctx = context.get_agent_result("generate")
    if generate_ctx:
        print(f"Generation step status: {generate_ctx.status.value}")
    
    return context


# ==================== Main Function ====================

def main():
    """Main function - run all examples"""
    print("=" * 60)
    print("🤖 Base Agent Framework - Usage Examples")
    print("=" * 60)
    
    # Check configuration
    if config.LLM_API_KEY == "your-llm-api-key-here":
        print("\n⚠️ Warning: Please configure LLM_API_KEY in config.py")
        print("   Currently using example mode, real API will not be called\n")
        return 1
    
    try:
        # Run examples
        example_direct_agent()
        example_simple_workflow()
        example_full_workflow()
        example_conditional_workflow()
        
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
