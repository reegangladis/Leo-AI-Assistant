class TaskValidator:

    SUPPORTED_ACTIONS = {
    "weather": ["handle"],
    "browser": ["handle"],
    "time": ["handle"],
    "date": ["handle"],
    "gmail": ["handle"],
    "music": ["handle"],
    "task": ["handle"],
    "reminder": ["handle"],
    "memory": ["handle"],
    "ai": ["handle"]
}

    @classmethod
    def validate(cls, task):

        # Tool exists
        if task.tool not in cls.SUPPORTED_ACTIONS:

            return False, f"Unknown tool: {task.tool}"

        # Action exists
        if task.action not in cls.SUPPORTED_ACTIONS[task.tool]:

            return False, (
                f"Unsupported action "
                f"'{task.action}' "
                f"for tool '{task.tool}'"
            )

        # Parameters must exist
        if task.parameters is None:

            task.parameters = {}

        return True, None