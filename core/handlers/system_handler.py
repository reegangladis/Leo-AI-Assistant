from modules.system_module import SystemModule


class SystemHandler:

    @staticmethod
    def handle(command):

        command = command.lower()

        if "notepad" in command:
            SystemModule.open_notepad()
            return "Opening Notepad."

        elif "calculator" in command:
            SystemModule.open_calculator()
            return "Opening Calculator."

        return "System command not recognized."