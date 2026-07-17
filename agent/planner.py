from agent.ai_planner import AIPlanner
from agent.task_factory import TaskFactory
from agent.compatibility import CompatibilityLayer


class Planner:

    def __init__(self):

        self.ai = AIPlanner()

    def plan(self, command):

        # ----------------------------
        # Get AI-generated task list
        # ----------------------------
        try:
            task_dicts = self.ai.plan(command)
        except Exception as e:
            print(f"AI Planner exception: {e}")
            task_dicts = []

        # If it fell back to default AI handler, check if we can run it locally first
        if not task_dicts or (len(task_dicts) == 1 and task_dicts[0].get("tool") == "ai"):
            local_plan = self._local_fallback_plan(command)
            if local_plan:
                task_dicts = local_plan

        print("\n========== AI TASKS ==========")
        print(task_dicts)
        print("==============================\n")

        agent_tasks = []

        # ----------------------------
        # Convert dictionaries to AgentTask
        # ----------------------------

        for task_dict in task_dicts:

            try:

                # Convert JSON -> AgentTask
                task = TaskFactory.create(task_dict)

                # Adapt to existing handlers
                task = CompatibilityLayer.adapt(
                    task,
                    command
                )

                agent_tasks.append(task)

            except Exception as e:

                print(
                    f"Planner Error: {e}"
                )

        # ----------------------------
        # Fallback if planner fails
        # ----------------------------

        if not agent_tasks:

            fallback = TaskFactory.create(
                {
                    "tool": "ai",
                    "action": "handle",
                    "parameters": {
                        "command": command
                    }
                }
            )

            fallback = CompatibilityLayer.adapt(
                fallback,
                command
            )

            agent_tasks.append(fallback)

        print("\n====== FINAL AGENT TASKS ======\n")

        for task in agent_tasks:

            print(task)

        print("\n===============================\n")

        return agent_tasks

    def _local_fallback_plan(self, command: str) -> list:
        cmd = command.lower().strip()
        
        # 1. YouTube playback / searches containing play & youtube
        if "play" in cmd and "youtube" in cmd:
            return [{
                "tool": "browser",
                "action": "handle",
                "parameters": {
                    "command": command
                }
            }]
            
        # 2. Direct browser play command
        if cmd.startswith("play "):
            return [{
                "tool": "browser",
                "action": "handle",
                "parameters": {
                    "command": command
                }
            }]
            
        # 3. Open websites
        if any(keyword in cmd for keyword in ["open youtube", "open google", "open github", "open gmail"]):
            return [{
                "tool": "browser",
                "action": "handle",
                "parameters": {
                    "command": command
                }
            }]
            
        # 4. Search Google
        if cmd.startswith("search ") or "search on google" in cmd or "google search" in cmd:
            return [{
                "tool": "browser",
                "action": "handle",
                "parameters": {
                    "command": command
                }
            }]
            
        # 5. Time query
        if any(keyword in cmd for keyword in ["what time", "current time", "what's the time", "what is the time"]):
            return [{
                "tool": "time",
                "action": "handle",
                "parameters": {
                    "command": command
                }
            }]
            
        # 6. Date query
        if any(keyword in cmd for keyword in ["what date", "today's date", "what is today's date", "what's today's date", "current date"]):
            return [{
                "tool": "date",
                "action": "handle",
                "parameters": {
                    "command": command
                }
            }]

        return []