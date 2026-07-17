class PlannerOptimizer:

    @staticmethod
    def optimize(tasks):

        optimized = []

        for task in tasks:

            tool = task.get("tool", "").lower()

            action = task.get("action", "").lower()

            parameters = task.get(
                "parameters",
                {}
            )

            optimized.append({

                "tool": tool,

                "action": action,

                "parameters": parameters

            })

        return optimized