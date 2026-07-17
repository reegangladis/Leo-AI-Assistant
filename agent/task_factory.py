from agent.task import AgentTask


class TaskFactory:

    @staticmethod
    def create(task_dict):

        return AgentTask(

            tool=task_dict["tool"],

            action=task_dict["action"],

            parameters=task_dict.get(
                "parameters",
                {}
            )
        )