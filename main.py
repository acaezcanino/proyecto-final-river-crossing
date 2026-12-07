
import random
import time

from simulation.logger import Logger
from simulation.boat import Boat
from simulation.synchronization import Dock
from simulation.passenger import Passenger


NUM_TOURISTS = 12
NUM_RESIDENTS = 12


def validate_passenger_counts():
    if NUM_TOURISTS % 2 != 0 or NUM_RESIDENTS % 2 != 0:
        raise ValueError("Passenger counts must both be even.")

    if (NUM_TOURISTS + NUM_RESIDENTS) % 4 != 0:
        raise ValueError("Total passengers must be divisible by 4.")


def main():
    validate_passenger_counts()

    logger = Logger()
    boat = Boat(logger)
    dock = Dock(logger)

    passengers = []

    for i in range(1, NUM_RESIDENTS + 1):
        passengers.append(
            Passenger(i, "Resident", dock, boat, logger)
        )

    for i in range(1, NUM_TOURISTS + 1):
        passengers.append(
            Passenger(i, "Tourist", dock, boat, logger)
        )

    # Randomize passenger arrival order
    random.shuffle(passengers)

    logger.log_event("Starting the River Crossing simulation.")

    # Start passengers with randomized delays
    for passenger in passengers:
        time.sleep(random.uniform(4, 8))
        passenger.start()

    # Wait for every passenger thread to finish
    for passenger in passengers:
        passenger.join()

    logger.log_event("Simulation completed.")
    logger.log_event(
        f"Total successful crossings: {boat.crossing_count}"
    )


if __name__ == "__main__":
    main()
