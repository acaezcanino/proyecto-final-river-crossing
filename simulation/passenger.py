import threading
class Passenger:
        def __init__(self, passenger_id, group):
                self.passenger_id = passenger_id
                self.group = group

                self.thread = threading.Thread(target=self.run)

        def run(self):
                print(f"Passenger {self.passenger_id} ({self.group}) has arrived.")

        def start(self):
                self.thread.start()

        def join(self):
                self.thread.join()