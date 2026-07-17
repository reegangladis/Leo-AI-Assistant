from agent.planner import Planner
from agent.executor import Executor
from agent.tool_registry import ToolRegistry

from agent.tools.weather_tool import WeatherTool
from agent.tools.time_tool import TimeTool
from agent.tools.browser_tool import BrowserTool
from agent.tools.reminder_tool import ReminderTool
from agent.tools.task_tool import TaskTool
from agent.tools.gmail_tool import GmailTool
from agent.tools.music_tool import MusicTool
from agent.tools.memory_tool import MemoryTool
from agent.tools.date_tool import DateTool
from agent.tools.ai_tool import AITool
from agent.tools.document_tool import DocumentTool
from agent.tools.file_assistant_tool import FileAssistantTool


class Agent:

    def __init__(self):

        self.registry = ToolRegistry()
        self.planner = Planner()
        self.executor = Executor(self.registry)

        # ----------------------------
        # Load Plugins
        # ----------------------------
        from plugins.plugin_manager import PluginManager
        self.plugin_manager = PluginManager(self.registry)
        self.plugin_manager.load_plugins()

        # ----------------------------
        # Register Tools
        # ----------------------------

        self.register_tool(
            "weather",
            WeatherTool()
        )

        self.register_tool(
            "time",
            TimeTool()
        )

        self.register_tool(
            "browser",
            BrowserTool()
        )

        self.register_tool(
            "reminder",
            ReminderTool()
        )

        self.register_tool(
            "task",
            TaskTool()
        )

        self.register_tool(
            "gmail",
            GmailTool()
        )

        self.register_tool(
            "music",
            MusicTool()
        )

        self.register_tool(
            "memory",
            MemoryTool()
        )

        self.register_tool(
            "date",
            DateTool()
        )

        self.register_tool(
            "ai",
            AITool()
        )

        self.register_tool(
            "document",
            DocumentTool()
        )

        self.register_tool(
            "file_assistant",
            FileAssistantTool()
        )

    # ----------------------------
    # Register Tool
    # ----------------------------

    def register_tool(self, name, tool):

        self.registry.register(
            name,
            tool
        )

    # ----------------------------
    # Run Agent
    # ----------------------------

    def run(self, command):
        from ai.config_manager import AIConfigManager
        config = AIConfigManager()
        
        # 1. Check if advanced reasoning mode is enabled
        if config.get("reasoning_mode"):
            print("\n========== REASONING AGENT LOOP STARTED ==========")
            from ai.prompt_manager import PromptManager
            from ai.provider_manager import ProviderManager
            from agent.json_parser import JSONParser
            from agent.task_factory import TaskFactory
            from agent.compatibility import CompatibilityLayer
            
            reasoning_log = []
            reasoning_log.append(f"🌀 **Goal**: Boss requested: '{command}'")
            print(f"Goal: {command}")
            
            # Initial Plan
            tasks = self.planner.plan(command)
            plan_str = ", ".join(f"{t.tool}.{t.action}" for t in tasks)
            reasoning_log.append(f"📋 **Plan**: Formulated initial steps: {plan_str if plan_str else 'none'}")
            print(f"Plan: {plan_str}")
            
            completed_history = []
            remaining_tasks = list(tasks)
            final_response = ""
            tools_list = "weather, browser, time, date, gmail, music, task, reminder, memory, ai"
            
            max_turns = 5
            turn = 0
            
            while turn < max_turns:
                print(f"\n[Reasoning Cycle {turn+1}/{max_turns}]")
                
                # Execute next task if available
                if remaining_tasks:
                    task = remaining_tasks.pop(0)
                    exec_msg = f"⚙️ **Execute**: Running task: {task.tool}.{task.action}"
                    reasoning_log.append(exec_msg)
                    print(exec_msg)
                    
                    # Execute single task
                    result = self.executor.execute([task])
                    obs_msg = f"👁️ **Observe**: Result: {result}"
                    reasoning_log.append(obs_msg)
                    print(obs_msg)
                    
                    # Observe
                    completed_history.append({
                        "task": f"{task.tool}.{task.action}({task.parameters.get('command', '')})",
                        "observation": result
                    })
                
                # Reflect
                reflect_prompt_msg = f"🧠 **Reflect**: Thinking about current progress..."
                reasoning_log.append(reflect_prompt_msg)
                print(reflect_prompt_msg)
                
                prompt = PromptManager.get(
                    "reasoning",
                    goal=command,
                    completed=str(completed_history),
                    tools=tools_list
                )
                
                try:
                    provider = ProviderManager.get_provider()
                    response = provider.ask(prompt)
                    res_data = JSONParser.extract(response)
                    
                    if isinstance(res_data, list) and len(res_data) > 0:
                        res_dict = res_data[0]
                    elif isinstance(res_data, dict):
                        res_dict = res_data
                    else:
                        res_dict = {"status": "CONTINUE", "reflection": "Invalid JSON type returned."}
                except Exception as e:
                    print(f"Reflection prompt failed/parsed incorrectly: {e}")
                    res_dict = {"status": "CONTINUE", "reflection": str(e)}
                
                status = str(res_dict.get("status", "CONTINUE")).upper()
                reflection = res_dict.get("reflection", "")
                
                ref_log_msg = f"💭 **Reflect**: Decision: {status}. Thought: {reflection}"
                reasoning_log.append(ref_log_msg)
                print(ref_log_msg)
                
                if status == "COMPLETED":
                    final_response = res_dict.get("message", "")
                    if not final_response:
                        final_response = "I have completed the tasks, Boss."
                    reasoning_log.append("✨ **Complete**: Goal successfully achieved.")
                    break
                elif status == "REPLAN":
                    new_plan_dicts = res_dict.get("new_plan", [])
                    replan_str = ", ".join(f"{t.get('tool')}.{t.get('action')}" for t in new_plan_dicts)
                    replan_msg = f"🔁 **Re-plan**: Dynamically adjusting execution steps to: {replan_str}"
                    reasoning_log.append(replan_msg)
                    print(replan_msg)
                    
                    # Parse and replace remaining tasks
                    remaining_tasks = []
                    for td in new_plan_dicts:
                        try:
                            t_obj = TaskFactory.create(td)
                            t_obj = CompatibilityLayer.adapt(t_obj, command)
                            remaining_tasks.append(t_obj)
                        except Exception as ex:
                            print(f"Failed to adapt re-planned task: {ex}")
                
                # If there's no tasks left and we didn't re-plan, we are done
                if not remaining_tasks:
                    reasoning_log.append("✨ **Complete**: Finished remaining tasks.")
                    print("No tasks remaining. Concluding execution.")
                    break
                    
                turn += 1
            
            if not final_response:
                final_response = "I have completed the plan, Boss. Here are the observations:\n"
                for h in completed_history:
                    final_response += f"- Task: {h['task']} -> Observation: {h['observation']}\n"
            
            # Append formatted reasoning logs to the final text response
            log_output = "\n\n**Thought Log:**\n" + "\n".join(reasoning_log)
            final_response += log_output
            
            print("========== REASONING AGENT LOOP COMPLETED ==========\n")
            return final_response
            
        else:
            # Fallback to standard fast single-pass execution to maintain backward compatibility
            tasks = self.planner.plan(command)
            return self.executor.execute(tasks)