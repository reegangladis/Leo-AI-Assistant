import json
from ai.provider_manager import ProviderManager
from agent.json_parser import JSONParser
from agent.validator import TaskValidator
from agent.task_factory import TaskFactory

class ReasoningEngine:
    """Implements planning reflection and self-correction loops to ensure valid execution plans."""
    
    MAX_ATTEMPTS = 3

    @classmethod
    def execute_reasoning_loop(cls, command: str, planner_prompt_template: str) -> list:
        """Runs the planner prompt, validates the resulting plan, and re-prompts the LLM with error details if validation fails."""
        provider = ProviderManager.get_provider()
        prompt = planner_prompt_template.format(command=command)
        
        attempt = 0
        error_feedback = ""
        
        while attempt < cls.MAX_ATTEMPTS:
            # Inject error feedback if previous plan failed validation
            if error_feedback:
                current_prompt = (
                    f"{prompt}\n\n"
                    f"### REFLECTION / CORRECTION REPORT ###\n"
                    f"Your previous planning output was invalid. Please review and resolve the errors below:\n"
                    f"{error_feedback}\n"
                    f"Correct your plan and return ONLY the valid JSON array."
                )
            else:
                current_prompt = prompt
                
            response = provider.ask(current_prompt)
            
            try:
                # Extract plan list from markdown wrappers
                tasks = JSONParser.extract(response)
                
                # Perform component-level validation
                all_valid = True
                validation_errors = []
                
                for idx, task_dict in enumerate(tasks):
                    try:
                        task_obj = TaskFactory.create(task_dict)
                        valid, err = TaskValidator.validate(task_obj)
                        if not valid:
                            all_valid = False
                            validation_errors.append(f"Task #{idx+1} invalid: {err} (Task JSON: {task_dict})")
                    except Exception as ex:
                        all_valid = False
                        validation_errors.append(f"Task #{idx+1} format parse error: {ex} (Task JSON: {task_dict})")
                
                if all_valid:
                    return tasks
                else:
                    error_feedback = "\n".join(validation_errors)
                    
            except Exception as e:
                error_feedback = f"JSON decoding failed. Ensure you output a raw JSON array. Details: {str(e)}"
                
            attempt += 1
            
        # Fallback to empty list (planner will fallback to default AI chat task)
        return []
