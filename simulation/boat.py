class Boat:
    def __init__(self, logger):
        self.capacity = 4
        self.crossing_count = 0
        self.logger = logger

    def cross(self, passengers):
        """Validate and transport four passengers across the river."""

        if len(passengers) != self.capacity:
            raise ValueError("The boat requires exactly 4 passengers!")

        tourists = sum(
            passenger.startswith("Tourist")
            for passenger in passengers
        )

        residents = len(passengers) - tourists

        if (tourists, residents) not in [(4, 0), (0, 4), (2, 2)]:
            raise ValueError(
                f"Invalid passenger combination: {passengers}"
            )

        self.crossing_count += 1

        self.logger.log_event(
            f"Boat is crossing with: {', '.join(passengers)}"
        )

        self.logger.log_event(
            f"Crossing #{self.crossing_count} completed."
        )
