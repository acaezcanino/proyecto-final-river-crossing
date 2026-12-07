
import threading


class Passenger:
    def __init__(self, passenger_id, group, dock, boat, logger):
        self.passenger_id = passenger_id
        self.group = group
        self.dock = dock
        self.boat = boat
        self.logger = logger

        self.thread = threading.Thread(
            target=self.run,
            name=f"{group}-{passenger_id}"
        )

    def run(self):
        # 1. Passenger arrives
        self.logger.log_event(
            f"Passenger {self.passenger_id} ({self.group}) has arrived."
        )

        # 2. Register at the dock and determine captain status
        is_captain = self.dock.arrive(self.group)

        # 3. Wait for permission and board
        self.dock.board(self.group, self.thread.name)

        # 4. Wait until all four passengers have boarded
        self.dock.wait_all_aboard()

        # 5. Only the captain coordinates the crossing
        if is_captain:
            try:
                passengers = self.dock.take_passenger_list()
                self.boat.cross(passengers)
            finally:
                self.dock.release()

    def start(self):
        self.thread.start()

    def join(self):
        self.thread.join()
