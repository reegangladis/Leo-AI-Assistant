import queue


class NotificationManager:

    notifications = queue.Queue()

    @staticmethod
    def notify(title, message):
        NotificationManager.notifications.put(
            (title, message)
        )

    @staticmethod
    def get():
        if NotificationManager.notifications.empty():
            return None

        return NotificationManager.notifications.get()