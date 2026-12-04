import threading
from simulation.passenger import Passenger

def test_resident_creation():
    passenger = Passenger(1, "Resident")

    assert passenger.passenger_id == 1
    assert passenger.group == "Resident"

def test_tourist_creation():
    passenger = Passenger(2, "Tourist")

    assert passenger.passenger_id == 2
    assert passenger.group == "Tourist"

def test_passenger_arrival(capsys):
    passenger = Passenger(1, "Resident")

    passenger.run()

    captured = capsys.readouterr()

    assert captured.out.strip() == (
        "Passenger 1 (Resident) has arrived."
    )

def test_passenger_has_thread():
    passenger = Passenger(1, "Resident")

    assert isinstance(passenger.thread, threading.Thread)