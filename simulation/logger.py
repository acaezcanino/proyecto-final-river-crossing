import threading
from datetime import datetime


class Logger:
    def __init__(self):
        self.lock = threading.Lock()

    def log_event(self, message):
        with self.lock:
            timestamp = datetime.now().strftime("%H:%M:%S")
            thread_name = threading.current_thread().name

            print(f"[{timestamp}] [{thread_name}] {message}")
