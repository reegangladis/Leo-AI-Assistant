from dataclasses import dataclass


@dataclass
class AgentTask:

    tool: str
    action: str
    parameters: dict