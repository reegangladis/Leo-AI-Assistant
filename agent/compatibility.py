class CompatibilityLayer:

    @staticmethod
    def adapt(task, original_command):

        # Ensure parameters exist
        if task.parameters is None:
            task.parameters = {}

        # Always pass the original command
        task.parameters["command"] = original_command

        # Every existing handler uses "handle"
        task.action = "handle"

        return task