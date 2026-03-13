"""
Workflow orchestration module
Based on CrewAI and sequential execution patterns, providing flexible workflow definition and execution capabilities
"""

from __future__ import annotations

import time
import uuid
from typing import List, Dict, Any, Optional, Callable, Union
from dataclasses import dataclass, field

from crewai import Agent as CrewAgent, Task, Crew, Process

import config
from schemas import (
    WorkflowContext, WorkflowStatus, AgentContext, AgentStatus,
    WorkflowDefinition, WorkflowStep,
)
from llm_utils import get_llm
from agents.base import BaseAgent


class WorkflowEngine:
    """
    Workflow engine
    
    Supports two execution modes:
    1. Sequential execution mode (recommended): Directly calls Agents, more flexible and controllable
    2. CrewAI mode: Uses CrewAI orchestration, suitable for complex collaboration scenarios
    
    Example:
        # Define workflow
        workflow_def = WorkflowDefinition(
            name="Data Processing Pipeline",
            steps=[
                WorkflowStep(
                    name="extract",
                    agent_class=ExtractAgent,
                    inputs_mapping={"text": "input_text"},
                    outputs_mapping={"entities": "extracted_entities"},
                ),
                WorkflowStep(
                    name="transform",
                    agent_class=TransformAgent,
                    inputs_mapping={"data": "extracted_entities"},
                ),
            ]
        )
        
        # Execute
        engine = WorkflowEngine(workflow_def)
        result = engine.run(input_text="raw text")
    """
    
    def __init__(
        self,
        workflow_def: WorkflowDefinition,
        use_crewai: bool = False,
    ):
        """
        Initialize workflow engine
        
        Args:
            workflow_def: Workflow definition
            use_crewai: Whether to use CrewAI mode
        """
        self.workflow_def = workflow_def
        self.use_crewai = use_crewai
        self._agents: Dict[str, BaseAgent] = {}
    
    def run(self, **initial_inputs) -> WorkflowContext:
        """
        Execute workflow
        
        Args:
            **initial_inputs: Initial input data
        
        Returns:
            WorkflowContext execution context
        """
        if self.use_crewai:
            return self._run_with_crewai(**initial_inputs)
        else:
            return self._run_sequential(**initial_inputs)
    
    def _run_sequential(self, **initial_inputs) -> WorkflowContext:
        """
        Sequential execution mode (recommended)
        
        Features:
        - More flexible data passing
        - Better error handling
        - Support for conditional execution
        - Better debugging experience
        """
        workflow_id = f"{self.workflow_def.name}_{uuid.uuid4().hex[:8]}"
        context = WorkflowContext(
            workflow_id=workflow_id,
            global_state=initial_inputs.copy(),
            execution_order=[step.name for step in self.workflow_def.steps],
            status=WorkflowStatus.RUNNING,
            start_time=time.time(),
        )
        
        print(f"[Workflow] Starting execution: {self.workflow_def.name}")
        print(f"[Workflow] Total {len(self.workflow_def.steps)} steps")
        print("-" * 60)
        
        for i, step in enumerate(self.workflow_def.steps, 1):
            print(f"\n[Workflow] Step {i}/{len(self.workflow_def.steps)}: {step.name}")
            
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
            
            # Prepare input data
            agent_inputs = self._prepare_agent_inputs(step, context)
            print(f"[Workflow] Input parameters: {list(agent_inputs.keys())}")
            
            # Create and execute Agent
            try:
                agent = self._get_or_create_agent(step)
                agent_ctx = agent.execute(**agent_inputs)
                context.set_agent_result(step.name, agent_ctx)
                
                # Process output mapping
                if agent_ctx.status == AgentStatus.SUCCESS:
                    self._process_outputs(step, agent_ctx, context)
                    print(f"[Workflow] Step completed: {step.name} ✅")
                else:
                    print(f"[Workflow] Step failed: {step.name} ❌")
                    print(f"[Workflow] Error: {agent_ctx.error_message}")
                    
                    if self.workflow_def.on_error == "stop":
                        context.status = WorkflowStatus.FAILED
                        break
                    elif self.workflow_def.on_error == "retry" and step.retries > 0:
                        # Retry logic
                        for retry in range(step.retries):
                            print(f"[Workflow] Retry {retry + 1}...")
                            agent_ctx = agent.execute(**agent_inputs)
                            if agent_ctx.status == AgentStatus.SUCCESS:
                                context.set_agent_result(step.name, agent_ctx)
                                self._process_outputs(step, agent_ctx, context)
                                break
                        else:
                            context.status = WorkflowStatus.FAILED
                            break
            
            except Exception as e:
                print(f"[Workflow] Exception: {e}")
                agent_ctx = AgentContext(
                    task_id=f"{step.name}_error",
                    inputs=agent_inputs,
                    status=AgentStatus.FAILED,
                    error_message=str(e),
                )
                context.set_agent_result(step.name, agent_ctx)
                
                if self.workflow_def.on_error == "stop":
                    context.status = WorkflowStatus.FAILED
                    break
            
            context.current_step = i
        
        # Complete workflow
        if context.status == WorkflowStatus.RUNNING:
            context.status = WorkflowStatus.COMPLETED
        
        context.end_time = time.time()
        duration = context.end_time - context.start_time
        print("\n" + "=" * 60)
        print(f"[Workflow] Execution completed: {context.status.value}")
        print(f"[Workflow] Duration: {duration:.2f} seconds")
        print("=" * 60)
        
        return context
    
    def _run_with_crewai(self, **initial_inputs) -> WorkflowContext:
        """
        Execute workflow using CrewAI
        
        Suitable for scenarios requiring complex collaboration and conversation
        """
        workflow_id = f"{self.workflow_def.name}_{uuid.uuid4().hex[:8]}"
        context = WorkflowContext(
            workflow_id=workflow_id,
            global_state=initial_inputs.copy(),
            status=WorkflowStatus.RUNNING,
            start_time=time.time(),
        )
        
        llm = get_llm(
            model=config.LLM_MODEL,
            base_url=config.LLM_BASE_URL,
            api_key=config.LLM_API_KEY,
        )
        
        # Create CrewAI Agents and Tasks
        crew_agents = []
        crew_tasks = []
        
        for step in self.workflow_def.steps:
            # Create CrewAI Agent
            crew_agent = CrewAgent(
                role=step.agent_class.__name__,
                goal=step.agent_class.__doc__ or "Complete task",
                backstory=f"Professional {step.agent_class.__name__}",
                llm=llm,
                verbose=config.DEBUG,
            )
            crew_agents.append(crew_agent)
            
            # Create task description
            task_description = self._create_task_description(step, context)
            
            task = Task(
                description=task_description,
                agent=crew_agent,
                expected_output=f"Output from {step.name}",
            )
            crew_tasks.append(task)
        
        # Create and execute Crew
        crew = Crew(
            agents=crew_agents,
            tasks=crew_tasks,
            process=Process.sequential,
            verbose=config.DEBUG,
        )
        
        try:
            result = crew.kickoff()
            context.global_state["crew_result"] = str(result)
            context.status = WorkflowStatus.COMPLETED
        except Exception as e:
            context.status = WorkflowStatus.FAILED
            context.global_state["error"] = str(e)
        
        context.end_time = time.time()
        return context
    
    def _prepare_agent_inputs(
        self, 
        step: WorkflowStep, 
        context: WorkflowContext
    ) -> Dict[str, Any]:
        """Prepare Agent input data"""
        inputs = {}
        
        for agent_input, source in step.inputs_mapping.items():
            if source in context.global_state:
                inputs[agent_input] = context.global_state[source]
            elif source.startswith("inputs."):
                # Get from initial input
                key = source.replace("inputs.", "")
                if key in context.global_state:
                    inputs[agent_input] = context.global_state[key]
            elif source.startswith("results."):
                # Get from other Agent results
                parts = source.replace("results.", "").split(".")
                if len(parts) >= 2:
                    agent_name = parts[0]
                    result_key = ".".join(parts[1:])
                    agent_ctx = context.get_agent_result(agent_name)
                    if agent_ctx and agent_ctx.outputs:
                        inputs[agent_input] = agent_ctx.outputs.get(result_key)
        
        return inputs
    
    def _process_outputs(
        self,
        step: WorkflowStep,
        agent_ctx: AgentContext,
        context: WorkflowContext,
    ):
        """Process Agent outputs and update context"""
        for output_key, target in step.outputs_mapping.items():
            if output_key in agent_ctx.outputs:
                context.global_state[target] = agent_ctx.outputs[output_key]
    
    def _get_or_create_agent(self, step: WorkflowStep) -> BaseAgent:
        """Get or create Agent instance"""
        if step.name not in self._agents:
            self._agents[step.name] = step.agent_class()
        return self._agents[step.name]
    
    def _create_task_description(self, step: WorkflowStep, context: WorkflowContext) -> str:
        """Create task description for CrewAI"""
        inputs = self._prepare_agent_inputs(step, context)
        inputs_str = "\n".join([f"{k}: {v}" for k, v in inputs.items()])
        
        return f"""Execute {step.name} task.

Input data:
{inputs_str}

Please complete this task according to your professional expertise."""


class SimpleWorkflow:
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
        self.name = name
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
        
        engine = WorkflowEngine(workflow_def, use_crewai=False)
        return engine.run(**initial_inputs)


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
    from typing import Tuple
    
    # Execute Agent1
    print(f"[TwoAgentFlow] Executing Agent1: {agent1.config.name}")
    ctx1 = agent1.execute(**agent1_input)
    
    if ctx1.status != AgentStatus.SUCCESS:
        print(f"[TwoAgentFlow] Agent1 execution failed")
        return ctx1, None
    print(ctx1)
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
        WorkflowEngine instance
    
    Example:
        engine = create_sequential_workflow("my_flow", [
            (ExtractAgent, {"text": "input_text"}),
            (AnalyzeAgent, {"data": "results.ExtractAgent.result"}),
        ])
        result = engine.run(input_text="xxx")
    """
    workflow_def = WorkflowDefinition(
        name=name,
        description=f"Sequential workflow: {name}",
        steps=[
            WorkflowStep(
                name=f"step_{i}_{agent_class.__name__}",
                agent_class=agent_class,
                inputs_mapping=inputs_mapping,
            )
            for i, (agent_class, inputs_mapping) in enumerate(steps)
        ],
    )
    
    return WorkflowEngine(workflow_def, use_crewai=False)
