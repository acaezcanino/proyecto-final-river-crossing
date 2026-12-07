"""
synchronization.py - Dock class (River Crossing, Little Book of Semaphores 5.2)

The Dock works as a Monitor: keeps the shared counters together with the mutex, semaphores and
barrier that protect them. Boats: 4 tourists, 4 residents, or 2 + 2 (never 3 + 1).
"""

import threading
import time


class Dock:
    def __init__(self, logger, board_time=0.2):
        # Shared logger (same one for every passenger)
        self.logger = logger

        # Mutex: one passenger at a time touches the counters
        self.mutex = threading.Semaphore(1)

        # Shared counters: passengers waiting at the dock
        self.tourists_waiting = 0
        self.residents_waiting = 0

        # Boarding gates: start closed (0) until a boat forms
        self.tourist_sem = threading.Semaphore(0)
        self.resident_sem = threading.Semaphore(0)

        # Waits for all 4 passengers to board (resets for each boat)
        self.barrier = threading.Barrier(4)

        # Names of passengers on the boat being filled (own lock)
        self.boat_lock = threading.Lock()
        self.current_boat = []

        # Boarding delay in seconds (0 in tests)
        self.board_time = board_time

    def arrive(self, kind):
        """Count the passenger and check if a boat forms.
        Returns True if this passenger is the captain.
        The captain keeps the mutex until its boat crosses."""
        self.mutex.acquire()                         # enter critical section

        # mine/others = waiting in my group / the other group
        # (same rules work for tourists and residents)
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

        if mine == 4:                                # Case A: 4 of my group
            my_sem.release(4)                        # let 4 of my group board
            mine = 0
            is_captain = True
            self.logger.log_event(f"Completed the group: 4 {kind}s -> is the CAPTAIN")

        elif mine == 2 and others >= 2:              # Case B: 2 + 2
            my_sem.release(2)                        # 2 of my group board
            other_sem.release(2)                     # 2 of the other group board
            others -= 2                              # extras of the other group keep waiting
            mine = 0
            is_captain = True
            self.logger.log_event("Completed the group: 2 Tourists + 2 Residents -> is the CAPTAIN")

        # No 3 + 1 case: gates only open as 4 or 2 + 2

        # Save the local copies back into the shared counters
        if kind == "Tourist":
            self.tourists_waiting, self.residents_waiting = mine, others
        else:
            self.residents_waiting, self.tourists_waiting = mine, others

        if not is_captain:
            self.logger.log_event(f"Waits at the dock (tourists={self.tourists_waiting}, "
                                  f"residents={self.residents_waiting})")
            self.mutex.release()                     # leave critical section

        return is_captain

    def board(self, kind, name):
        """Wait at your group's gate, then board."""
        # Blocks until arrive() releases a permit for this group
        if kind == "Tourist":
            self.tourist_sem.acquire()
        else:
            self.resident_sem.acquire()

        time.sleep(self.board_time)                  # simulate boarding

        with self.boat_lock:                         # several board at once
            self.current_boat.append(name)
            seats = len(self.current_boat)
        self.logger.log_event(f"Boards the boat ({seats}/4)")

    def wait_all_aboard(self):
        """Barrier: wait until all 4 passengers have boarded."""
        self.barrier.wait()

    def take_passenger_list(self):
        """Captain only: return the 4 names and empty the list for the next boat."""
        with self.boat_lock:
            passengers = self.current_boat.copy()
            self.current_boat.clear()
        return passengers

    def release(self):
        """Captain only: release the mutex kept since arrive(); the next boat can form."""
        self.mutex.release()