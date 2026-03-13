"""
Core data structure definitions
Defines input/output structures for all Agents
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any, Callable
from pydantic import BaseModel, Field
from enum import Enum


# ==================== Basic Enum Types ====================

class AgentStatus(str, Enum):
    """Agent execution status"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


class WorkflowStatus(str, Enum):
    """Workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# ==================== Agent Output Schema (for LLM structured output) ====================

class BaseOutputSchema(BaseModel):
    """Agent structured output base class"""
    status: str = Field(default="success", description="Execution status")
    message: str = Field(default="", description="Execution message/error description")


class LLMResponseSchema(BaseOutputSchema):
    """Generic LLM text response"""
    content: str = Field(default="", description="Response content")


# ==================== Runtime Context Classes ====================

@dataclass
class AgentContext:
    """Agent execution context"""
    task_id: str
    inputs: Dict[str, Any] = field(default_factory=dict)
    outputs: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    status: AgentStatus = AgentStatus.PENDING
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "task_id": self.task_id,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "metadata": self.metadata,
            "status": self.status.value,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "error_message": self.error_message,
        }


@dataclass
class WorkflowContext:
    """Workflow execution context"""
    workflow_id: str
    global_state: Dict[str, Any] = field(default_factory=dict)
    agent_results: Dict[str, AgentContext] = field(default_factory=dict)
    execution_order: List[str] = field(default_factory=list)
    current_step: int = 0
    status: WorkflowStatus = WorkflowStatus.PENDING
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    
    def get_agent_result(self, agent_name: str) -> Optional[AgentContext]:
        """Get execution result of specified Agent"""
        return self.agent_results.get(agent_name)
    
    def set_agent_result(self, agent_name: str, context: AgentContext):
        """Set Agent execution result"""
        self.agent_results[agent_name] = context
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "workflow_id": self.workflow_id,
            "global_state": self.global_state,
            "agent_results": {k: v.to_dict() for k, v in self.agent_results.items()},
            "execution_order": self.execution_order,
            "current_step": self.current_step,
            "status": self.status.value,
            "start_time": self.start_time,
            "end_time": self.end_time,
        }


# ==================== Workflow Definition Classes ====================

@dataclass
class WorkflowStep:
    """Workflow step definition"""
    name: str
    agent_class: type  # Agent class
    inputs_mapping: Dict[str, str] = field(default_factory=dict)  # Input mapping: {agent_input: source}
    outputs_mapping: Dict[str, str] = field(default_factory=dict)  # Output mapping: {agent_output: target}
    condition: Optional[Callable] = None  # Execution condition
    retries: int = 3  # Number of retries
    timeout: Optional[float] = None  # Timeout duration
    
    def should_execute(self, context: WorkflowContext) -> bool:
        """Determine whether this step should be executed"""
        if self.condition is None:
            return True
        return self.condition(context)


@dataclass
class WorkflowDefinition:
    """Workflow definition"""
    name: str
    description: str
    steps: List[WorkflowStep]
    on_error: str = "stop"  # "stop", "skip", "retry"
    max_retries: int = 3
