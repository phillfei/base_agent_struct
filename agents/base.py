"""
Agent base class module
All Agents should inherit from this class
"""

from __future__ import annotations

import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Generic, TypeVar, Optional, List, Dict, Any, Callable
from pydantic import BaseModel

import config
from schemas import AgentContext, AgentStatus
from llm_utils import call_structured_llm, call_chat_llm

T = TypeVar("T", bound=BaseModel)


@dataclass
class AgentConfig:
    """
    Agent configuration class
    
    Usage example:
        # Text mode (non-fixed JSON)
        AgentConfig(name="assistant", role="assistant", goal="answer questions")
        
        # Fixed JSON mode (requires passing schema)
        AgentConfig(
            name="planner", 
            role="planner", 
            goal="generate plan",
            use_json_mode=True,  # Enable JSON mode
            json_schema=MyOutputSchema,  # Pass schema
        )
    """
    name: str
    role: str
    goal: str
    backstory: str = ""
    temperature: float = 0.7
    max_retries: int = 3
    timeout: Optional[float] = None
    
    # JSON mode settings
    use_json_mode: bool = False  # Whether to use fixed JSON format output
    json_schema: Optional[type] = None  # JSON Schema (Pydantic BaseModel)


class BaseAgent(ABC, Generic[T]):
    """
    Agent base class
    
    All Agents should inherit from this class and implement the `run` method
    
    Example:
        # 1. Define output schema (required for fixed JSON mode)
        class MyOutput(BaseModel):
            result: str
            score: int
        
        # 2. Create Agent
        class MyAgent(BaseAgent[MyOutput]):
            def __init__(self):
                super().__init__(AgentConfig(
                    name="my_agent",
                    role="assistant",
                    goal="complete task",
                    use_json_mode=True,  # Enable JSON mode
                    json_schema=MyOutput,  # Pass schema
                ))
            
            def run(self, input: str) -> MyOutput:
                # Get system prompt (JSON mode will automatically add format requirements)
                system_prompt = self.get_system_prompt()
                
                # Call structured LLM (fixed JSON mode)
                result = self._call_llm_with_schema(
                    schema=self.config.json_schema,
                    system_prompt=system_prompt,
                    user_content=input,
                )
                return result or MyOutput(result="", score=0)
    """
    
    def __init__(self, agent_config: Optional[AgentConfig] = None):
        """
        Initialize Agent
        
        Args:
            agent_config: Agent configuration, if None subclass must set configuration
        """
        if agent_config:
            self.config = agent_config
        else:
            self.config = self._create_default_config()
        
        self._execution_history: List[AgentContext] = []
    
    def _create_default_config(self) -> AgentConfig:
        """Create default configuration, subclass can override"""
        return AgentConfig(
            name=self.__class__.__name__,
            role="Assistant",
            goal="Complete tasks",
        )
    
    @abstractmethod
    def run(self, *args, **kwargs) -> T:
        """
        Execute Agent logic
        
        Subclass must implement this method
        
        Returns:
            Output result, type determined by generic parameter T
        """
        pass
    
    def execute(self, *args, **kwargs) -> AgentContext:
        """
        Execute and wrap result in AgentContext
        
        Automatically records execution history, catches exceptions
        
        Returns:
            AgentContext execution context
        """
        task_id = f"{self.config.name}_{uuid.uuid4().hex[:8]}"
        context = AgentContext(
            task_id=task_id,
            inputs=kwargs,
            status=AgentStatus.RUNNING,
            start_time=time.time(),
        )
        
        try:
            result = self.run(*args, **kwargs)
            context.outputs = {"result": result}
            context.status = AgentStatus.SUCCESS
            
            if isinstance(result, BaseModel):
                context.outputs["result_dict"] = result.model_dump()
        
        except Exception as e:
            context.status = AgentStatus.FAILED
            context.error_message = str(e)
            if config.DEBUG:
                import traceback
                traceback.print_exc()
        
        finally:
            context.end_time = time.time()
            self._execution_history.append(context)
        
        return context
    
    def _call_llm_with_schema(
        self,
        schema: type,
        system_prompt: str,
        user_content: str,
        model: Optional[str] = None,
    ) -> Optional[Any]:
        """
        Call LLM with fixed JSON format
        
        Note: When using this method, ensure system_prompt already contains JSON format requirements
        or call get_json_system_prompt() to get prompt with JSON requirements
        
        Args:
            schema: Pydantic BaseModel subclass (defines JSON format)
            system_prompt: System prompt
            user_content: User content
            model: Model name
        
        Returns:
            Parsed schema instance, returns None on failure
        """
        return call_structured_llm(
            schema=schema,
            system_prompt=system_prompt,
            user_content=user_content,
            model=model,
            temperature=self.config.temperature,
        )
    
    def _call_llm_text(
        self,
        system_prompt: str,
        user_content: str,
        model: Optional[str] = None,
    ) -> str:
        """
        Call regular text format LLM
        
        Args:
            system_prompt: System prompt
            user_content: User content
            model: Model name
        
        Returns:
            Generated text content
        """
        return call_chat_llm(
            system_prompt=system_prompt,
            user_content=user_content,
            model=model,
            temperature=self.config.temperature,
        )
    
    def get_system_prompt(self, include_json_hint: bool = False) -> str:
        """
        Get system prompt
        
        Args:
            include_json_hint: Whether to include JSON format hint
        
        Returns:
            System prompt
        """
        base_prompt = f"""You are {self.config.name}, {self.config.role}.

Your goal is: {self.config.goal}

Background: {self.config.backstory}

Please provide high-quality professional output based on user input."""
        
        # If JSON mode is enabled or explicitly requested, add JSON format instructions
        if self.config.use_json_mode or include_json_hint:
            if self.config.json_schema:
                # If schema exists, add field descriptions
                schema_fields = []
                for field_name, field_info in self.config.json_schema.model_fields.items():
                    desc = field_info.description or "No description"
                    schema_fields.append(f'  - "{field_name}": {desc}')
                
                fields_str = "\n".join(schema_fields)
                json_hint = f"""

[Important] You must output in JSON format, output must be a valid JSON object.
Required JSON fields are as follows:
{fields_str}

Do not include markdown code block markers (like ```json), return pure JSON string directly."""
            else:
                json_hint = """

[Important] You must output in JSON format, output must be a valid JSON object."""
            
            base_prompt += json_hint
        
        return base_prompt
    
    def get_execution_history(self) -> List[AgentContext]:
        """Get execution history"""
        return self._execution_history.copy()
    
    def clear_history(self):
        """Clear execution history"""
        self._execution_history.clear()
    
    def get_last_execution(self) -> Optional[AgentContext]:
        """Get last execution"""
        if self._execution_history:
            return self._execution_history[-1]
        return None


class SimpleAgent(BaseAgent[BaseModel]):
    """
    Simple Agent implementation
    Used for quickly creating prompt-based Agents
    
    Example:
        # Text mode
        agent = SimpleAgent(
            name="assistant",
            role="assistant",
            goal="answer questions",
        )
        
        # JSON mode
        agent = SimpleAgent(
            name="analyst",
            role="data analyst",
            goal="analyze data",
            use_json_mode=True,
            json_schema=AnalysisOutput,
        )
    """
    
    def __init__(
        self,
        name: str,
        role: str,
        goal: str,
        system_prompt: Optional[str] = None,
        use_json_mode: bool = False,
        json_schema: Optional[type] = None,
        temperature: float = 0.7,
    ):
        super().__init__(AgentConfig(
            name=name,
            role=role,
            goal=goal,
            temperature=temperature,
            use_json_mode=use_json_mode,
            json_schema=json_schema,
        ))
        self._system_prompt = system_prompt
    
    def run(self, user_input: str, **kwargs) -> BaseModel:
        """
        Execute simple Agent
        
        Args:
            user_input: User input
            **kwargs: Additional parameters
        
        Returns:
            Structured output or text result
        """
        system_prompt = self._system_prompt or self.get_system_prompt()
        
        if self.config.use_json_mode and self.config.json_schema:
            # JSON mode
            result = self._call_llm_with_schema(
                schema=self.config.json_schema,
                system_prompt=system_prompt,
                user_content=user_input,
            )
            return result if result else BaseModel()
        else:
            # Text mode
            text = self._call_llm_text(
                system_prompt=system_prompt,
                user_content=user_input,
            )
            class TextOutput(BaseModel):
                content: str
            return TextOutput(content=text)
