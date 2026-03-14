"""
Workflow orchestration module
Provides workflow definition and execution capabilities
"""

from __future__ import annotations

import time
import uuid
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

from schemas import (
    WorkflowContext, WorkflowStatus, AgentContext, AgentStatus,
    WorkflowDefinition, WorkflowStep,
)
from agents.base import BaseAgent


class WorkflowEngine:
    """
    Workflow engine base class
    
    Provides sequential execution mode for multi-agent workflows
    
    Example:
        class MyWorkflow(WorkflowEngine):
            def run(self):
                # Step 1
                agent1 = Agent1()
                result1 = agent1.run()
                
                # Step 2
                agent2 = Agent2()
                result2 = agent2.run(data=result1)
                
                return result2
    """
    
    def __init__(self, name: str = "workflow"):
        self.name = name
        self.workflow_id = f"{name}_{uuid.uuid4().hex[:8]}"
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
    
    def run(self, **kwargs) -> Any:
        """
        Execute workflow - to be implemented by subclasses
        
        Returns:
            Workflow execution result
        """
        raise NotImplementedError("Subclasses must implement run()")
    
    def _run_sequential(
        self,
        steps: List[WorkflowStep],
        initial_inputs: Dict[str, Any]
    ) -> WorkflowContext:
        """
        Sequential execution of workflow steps
        
        Args:
            steps: List of workflow steps
            initial_inputs: Initial input data
        
        Returns:
            Workflow execution context
        """
        self.start_time = time.time()
        
        context = WorkflowContext(
            workflow_id=self.workflow_id,
            global_state=initial_inputs.copy(),
            execution_order=[step.name for step in steps],
            status=WorkflowStatus.RUNNING,
            start_time=self.start_time,
        )
        
        for i, step in enumerate(steps, 1):
            print(f"[Workflow] Step {i}/{len(steps)}: {step.name}")
            
            try:
                # Create and execute agent
                agent = step.agent_class()
                agent_inputs = self._prepare_inputs(step, context)
                agent_ctx = agent.execute(**agent_inputs)
                
                context.set_agent_result(step.name, agent_ctx)
                
                if agent_ctx.status == AgentStatus.SUCCESS:
                    self._process_outputs(step, agent_ctx, context)
                    print(f"[Workflow] Step {step.name} completed ✅")
                else:
                    print(f"[Workflow] Step {step.name} failed ❌")
                    context.status = WorkflowStatus.FAILED
                    break
                    
            except Exception as e:
                print(f"[Workflow] Step {step.name} error: {e}")
                context.status = WorkflowStatus.FAILED
                break
        
        self.end_time = time.time()
        context.end_time = self.end_time
        
        if context.status == WorkflowStatus.RUNNING:
            context.status = WorkflowStatus.COMPLETED
        
        return context
    
    def _prepare_inputs(
        self,
        step: WorkflowStep,
        context: WorkflowContext
    ) -> Dict[str, Any]:
        """Prepare agent input data"""
        inputs = {}
        for agent_input, source in step.inputs_mapping.items():
            if source in context.global_state:
                inputs[agent_input] = context.global_state[source]
        return inputs
    
    def _process_outputs(
        self,
        step: WorkflowStep,
        agent_ctx: AgentContext,
        context: WorkflowContext
    ):
        """Process agent outputs and update context"""
        for output_key, target in step.outputs_mapping.items():
            if output_key in agent_ctx.outputs:
                context.global_state[target] = agent_ctx.outputs[output_key]
