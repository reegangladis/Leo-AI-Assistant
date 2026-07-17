from agent.tool import Tool


class DemoTool(Tool):

    def handle(
        self,
        action,
        parameters
    ):

        return "Demo Tool Executed Successfully!"