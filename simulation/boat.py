class Boat:
    def __init__(self):
        self.capacity = 4
        self.passengers = []

    def board(self, passenger_id, group):
        if len(self.passengers) >= self.capacity:
            raise ValueError("The boat is already full.")
        
        self.passengers.append({
            "passenger_id": passenger_id,
            "group": group
        })

    def reset(self):
        self.passengers.clear()