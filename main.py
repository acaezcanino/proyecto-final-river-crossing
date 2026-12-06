
from simulation.logger import Logger
from simulation.boat import Boat
from simulation.synchronization import Dock
from simulation.passenger import Passenger


def main():
    # 1. Create the shared components
    logger = Logger()
    boat = Boat(logger)
    dock = Dock(logger)

    # 2. Create the passengers
    passengers = []

    for i in range(1, 7):
        passengers.append(
            Passenger(i, "Resident", dock, boat, logger)
        )

    for i in range(1, 7):
        passengers.append(
            Passenger(i, "Tourist", dock, boat, logger)
        )

    # 3. Start all passenger threads
    logger.log_event("Starting the River Crossing simulation.")

    for passenger in passengers:
        passenger.start()

    # 4. Wait for all passenger threads to finish
    for passenger in passengers:
        passenger.join()

    # 5. Display the final results
    logger.log_event("Simulation completed.")
    logger.log_event(
        f"Total successful crossings: {boat.crossing_count}"
    )


if __name__ == "__main__":
    main()
