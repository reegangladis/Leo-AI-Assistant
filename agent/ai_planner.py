from agent.prompt_manager import PromptManager
from ai.reasoning_engine import ReasoningEngine
from agent.planner_optimizer import PlannerOptimizer

class AIPlanner:
    """Uses LLM models and validation feedback loops to generate reliable execution plans."""

    def plan(self, command: str) -> list:
        # Retrieve raw prompt template
        planner_prompt_template = PromptManager.PROMPTS["planner"]
        
        # Execute self-correcting planner reasoning loop
        task_dicts = ReasoningEngine.execute_reasoning_loop(command, planner_prompt_template)
        
        if not task_dicts:
            # Fallback to direct AI handler
            return [
                {
                    "tool": "ai",
                    "action": "handle",
                    "parameters": {
                        "command": command
                    }
                }
            ]
            
        return PlannerOptimizer.optimize(task_dicts)