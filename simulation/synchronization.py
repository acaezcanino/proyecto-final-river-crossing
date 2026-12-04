import threading
import time


class Dock:
    def __init__(self, logger, board_time=0.2):
        # Shared logger (received from main.py)
        self.logger = logger

        # Controls access to shared waiting counters
        self.mutex = threading.Semaphore(1)

        # Shared resource: how many passengers are waiting at the dock
        self.tourists_waiting = 0
        self.residents_waiting = 0

        # "Gates": start closed (0) and open when a boat forms
        self.tourist_sem = threading.Semaphore(0)
        self.resident_sem = threading.Semaphore(0)

        # Meeting point: nobody continues until all 4 have boarded
        self.barrier = threading.Barrier(4)

        # List of passengers on the boat that is filling up
        self.boat_lock = threading.Lock()
        self.current_boat = []

        # Time each passenger takes to board (0 in the tests)
        self.board_time = board_time

    def arrive(self, kind):
        """Count the passenger and check whether a valid boat forms.
        Returns True if this passenger is the captain.
        The captain does NOT release the mutex here."""
        self.mutex.acquire()                         # enter the critical section

        # Pick "my group" and "the other group"
        if kind == "Tourist":
            self.tourists_waiting += 1
            mine = self.tourists_waiting
            others = self.residents_waiting
            my_sem, other_sem = self.tourist_sem, self.resident_sem
        else:
            self.residents_waiting += 1
            mine = self.residents_waiting
            others = self.tourists_waiting
            my_sem, other_sem = self.resident_sem, self.tourist_sem

        is_captain = False

        if mine == 4:                                # Case A: 4 of the same group
            my_sem.release(4)
            mine = 0
            is_captain = True
            self.logger.log_event(f"Completed the group: 4 {kind}s -> is the CAPTAIN")

        elif mine == 2 and others >= 2:              # Case B: 2 + 2
            my_sem.release(2)
            other_sem.release(2)
            others -= 2
            mine = 0
            is_captain = True
            self.logger.log_event("Completed the group: 2 Tourists + 2 Residents -> is the CAPTAIN")

        # Save the updated counters back into the dock
        if kind == "Tourist":
            self.tourists_waiting, self.residents_waiting = mine, others
        else:
            self.residents_waiting, self.tourists_waiting = mine, others

        if not is_captain:
            self.logger.log_event(f"Waits at the dock (tourists={self.tourists_waiting}, "
                f"residents={self.residents_waiting})")
            self.mutex.release()                     # leave the critical section

        return is_captain

    def board(self, kind, name):
        """Wait at your group's gate and board the boat."""
        if kind == "Tourist":
            self.tourist_sem.acquire()
        else:
            self.resident_sem.acquire()

        time.sleep(self.board_time)

        with self.boat_lock:
            self.current_boat.append(name)
            seats = len(self.current_boat)
        self.logger.log_event(f"Boards the boat ({seats}/4)")

    def wait_all_aboard(self):
        """Barrier: wait until all 4 passengers have boarded."""
        self.barrier.wait()

    def take_passenger_list(self):
        """Captain only: copy the passenger list and empty it."""
        with self.boat_lock:
            passengers = self.current_boat.copy()
            self.current_boat.clear()
        return passengers

    def release(self):
        """Captain only: release the mutex so the next boat can form."""
        self.mutex.release()