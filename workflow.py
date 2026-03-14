"""
Workflow orchestration module
Provides workflow definition and execution capabilities
"""

from __future__ import annotations

import time
import uuid
from typing import List, Dict, Any, Optional, Callable, Union, Tuple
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
        self._agents: Dict[str, BaseAgent] = {}
    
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
        
        print(f"[Workflow] Starting execution: {self.name}")
        print(f"[Workflow] Total {len(steps)} steps")
        print("-" * 60)
        
        for i, step in enumerate(steps, 1):
            print(f"\n[Workflow] Step {i}/{len(steps)}: {step.name}")
            
            # Check execution condition
            if not step.should_execute(context):
                print(f"[Workflow] Skipping step: {step.name} (condition not met)")
                agent_ctx = AgentContext(
                    task_id=f"{step.name}_skipped",
                    inputs={},
                    status=AgentStatus.SKIPPED,
                )
                context.set_agent_result(step.name, agent_ctx)
                continue
            
            try:
                # Prepare and execute agent
                agent_inputs = self._prepare_inputs(step, context)
                print(f"[Workflow] Input parameters: {list(agent_inputs.keys())}")
                
                agent = self._get_or_create_agent(step)
                agent_ctx = agent.execute(**agent_inputs)
                
                context.set_agent_result(step.name, agent_ctx)
                
                if agent_ctx.status == AgentStatus.SUCCESS:
                    self._process_outputs(step, agent_ctx, context)
                    print(f"[Workflow] Step {step.name} completed ✅")
                else:
                    print(f"[Workflow] Step {step.name} failed ❌")
                    print(f"[Workflow] Error: {agent_ctx.error_message}")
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
        
        duration = self.end_time - self.start_time
        print("\n" + "=" * 60)
        print(f"[Workflow] Execution completed: {context.status.value}")
        print(f"[Workflow] Duration: {duration:.2f} seconds")
        print("=" * 60)
        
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
    
    def _get_or_create_agent(self, step: WorkflowStep) -> BaseAgent:
        """Get or create Agent instance"""
        if step.name not in self._agents:
            self._agents[step.name] = step.agent_class()
        return self._agents[step.name]


class SimpleWorkflow(WorkflowEngine):
    """
    Simple workflow
    
    Used for quickly creating linear workflows without defining WorkflowDefinition
    
    Example:
        workflow = SimpleWorkflow()
        workflow.add_step(AgentA, {"input": "data"})
        workflow.add_step(AgentB, {"data": "results.AgentA.output"})
        result = workflow.run(initial_data="xxx")
    """
    
    def __init__(self, name: str = "simple_workflow"):
        super().__init__(name)
        self.steps: List[Dict[str, Any]] = []
    
    def add_step(
        self,
        agent_class: type,
        inputs: Dict[str, str],
        name: Optional[str] = None,
    ) -> "SimpleWorkflow":
        """
        Add step
        
        Args:
            agent_class: Agent class
            inputs: Input mapping {agent_input: source}
            name: Step name, defaults to Agent class name
        
        Returns:
            self, supports chaining
        """
        step_name = name or agent_class.__name__
        self.steps.append({
            "name": step_name,
            "agent_class": agent_class,
            "inputs": inputs,
        })
        return self
    
    def run(self, **initial_inputs) -> WorkflowContext:
        """Execute workflow"""
        workflow_def = WorkflowDefinition(
            name=self.name,
            description=f"Simple workflow with {len(self.steps)} steps",
            steps=[
                WorkflowStep(
                    name=s["name"],
                    agent_class=s["agent_class"],
                    inputs_mapping=s["inputs"],
                )
                for s in self.steps
            ],
        )
        
        return self._run_sequential(workflow_def.steps, initial_inputs)


def run_two_agent_workflow(
    agent1: BaseAgent,
    agent2: BaseAgent,
    agent1_input: Dict[str, Any],
    agent2_input_mapping: Callable[[AgentContext], Dict[str, Any]],
) -> Tuple[AgentContext, AgentContext]:
    """
    Execute two-Agent coordination workflow
    
    Used for quickly coordinating interaction between two Agents
    
    Args:
        agent1: First Agent
        agent2: Second Agent
        agent1_input: Agent1 input
        agent2_input_mapping: Function to generate Agent2 input based on Agent1 result
    
    Returns:
        (Agent1 context, Agent2 context)
    
    Example:
        def map_input(agent1_ctx):
            return {
                "data": agent1_ctx.outputs.get("result"),
            }
        
        ctx1, ctx2 = run_two_agent_workflow(
            agent1=ExtractAgent(),
            agent2=AnalyzeAgent(),
            agent1_input={"text": "raw text"},
            agent2_input_mapping=map_input,
        )
    """
    # Execute Agent1
    print(f"[TwoAgentFlow] Executing Agent1: {agent1.config.name}")
    ctx1 = agent1.execute(**agent1_input)
    
    if ctx1.status != AgentStatus.SUCCESS:
        print(f"[TwoAgentFlow] Agent1 execution failed")
        return ctx1, None
    
    # Prepare Agent2 input
    agent2_input = agent2_input_mapping(ctx1)
    
    # Execute Agent2
    print(f"[TwoAgentFlow] Executing Agent2: {agent2.config.name}")
    ctx2 = agent2.execute(**agent2_input)
    
    return ctx1, ctx2


# ==================== Convenience Functions ====================

def create_sequential_workflow(
    name: str,
    steps: List[Tuple[type, Dict[str, str]]],
) -> WorkflowEngine:
    """
    Create sequential workflow
    
    Args:
        name: Workflow name
        steps: [(AgentClass, inputs_mapping), ...]
    
    Returns:
        SimpleWorkflow instance
    
    Example:
        engine = create_sequential_workflow("my_flow", [
            (ExtractAgent, {"text": "input_text"}),
            (AnalyzeAgent, {"data": "results.ExtractAgent.result"}),
        ])
        result = engine.run(input_text="xxx")
    """
    workflow = SimpleWorkflow(name)
    for agent_class, inputs_mapping in steps:
        workflow.add_step(agent_class, inputs_mapping)
    return workflow
