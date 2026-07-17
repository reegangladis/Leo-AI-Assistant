import re

from modules.task_module import TaskModule


class TaskHandler:

    @staticmethod
    def handle(command):

        command = command.lower().strip()

        # ---------------------------------
        # Add Task
        # ---------------------------------

        match = re.search(
            r"add (.+?) to (?:my )?(?:task|tasks|task list)",
            command
        )

        if match:

            task = match.group(1).strip()

            TaskModule.add(task)

            return f"✅ Task added:\n{task}"

        # ---------------------------------
        # Show Tasks
        # ---------------------------------

        if any(x in command for x in [
            "show my task",
            "show my tasks",
            "show tasks",
            "list task",
            "list tasks"
        ]):

            tasks = TaskModule.list()

            if not tasks:
                return "Your task list is empty."

            response = "📋 Your Tasks\n\n"

            for i, task in enumerate(tasks, start=1):
                response += f"{i}. {task}\n"

            return response

        # ---------------------------------
        # Remove Task
        # ---------------------------------

        match = re.search(
            r"(?:remove|delete) task (\d+)",
            command
        )

        if match:

            index = int(match.group(1)) - 1

            removed = TaskModule.remove(index)

            if removed:
                return f"🗑 Removed:\n{removed}"

            return "Invalid task number."

        # ---------------------------------
        # Clear Tasks
        # ---------------------------------

        if any(x in command for x in [
            "clear task",
            "clear tasks",
            "delete all tasks",
            "delete all task"
        ]):

            TaskModule.clear()

            return "✅ All tasks cleared."

        return "I couldn't understand the task command."