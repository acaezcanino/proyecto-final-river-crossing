
class Boat:
    def __init__(self):
        self.capacity = 4
        self.crossing_count = 0

    def cross(self, passengers):
        """Transport exactly four passengers across the river."""
        if len(passengers) != self.capacity:
            raise ValueError("The boat requires exactly 4 passengers!")

        self.crossing_count += 1

        print(
            f"Boat is crossing the river with: {', '.join(passengers)}"
        )

        print(f"Crossing #{self.crossing_count} completed.")
