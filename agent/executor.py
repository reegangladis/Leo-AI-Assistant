from agent.validator import TaskValidator


class Executor:

    def __init__(self, registry):

        self.registry = registry

    def execute(self, tasks):

        responses = []

        previous_result = None

        print("\n===================================")
        print("        AGENT EXECUTION")
        print("===================================\n")

        for index, task in enumerate(tasks, start=1):

            print(f"[Task {index}]")
            print(f"Tool      : {task.tool}")
            print(f"Action    : {task.action}")
            print(f"Parameters: {task.parameters}")

            # ----------------------------
            # Validate Task
            # ----------------------------

            valid, error = TaskValidator.validate(task)

            if not valid:

                print(f"❌ Validation Failed: {error}\n")

                responses.append(error)

                continue

            # ----------------------------
            # Get Tool
            # ----------------------------

            tool = self.registry.get(task.tool)

            if tool is None:

                error = f"Tool '{task.tool}' is not registered."

                print(f"❌ {error}\n")

                responses.append(error)

                continue

            # ----------------------------
            # Pass Previous Result
            # ----------------------------

            task.parameters["previous_result"] = previous_result

            # ----------------------------
            # Execute Tool
            # ----------------------------

            try:

                result = tool.handle(
                    task.action,
                    task.parameters
                )

                previous_result = result

                if result:

                    responses.append(result)

                print("✅ Success\n")

            except Exception as e:

                error = (
                    f"Execution failed in "
                    f"'{task.tool}' : {str(e)}"
                )

                print(f"❌ {error}\n")

                responses.append(error)

        print("===================================")
        print("      EXECUTION COMPLETED")
        print("===================================\n")

        return "\n\n".join(responses)