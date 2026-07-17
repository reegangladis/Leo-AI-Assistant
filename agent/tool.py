from abc import ABC, abstractmethod


class Tool(ABC):

    @abstractmethod
    def handle(
        self,
        action,
        parameters
    ):
        pass