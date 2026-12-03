class Passenger:
        def __init__(self, passenger_id, group):
                self.passenger_id = passenger_id
                self.group = group

        def run(self):
                print(f"Passenger {self.passenger_id} ({self.group}) has arrived.")