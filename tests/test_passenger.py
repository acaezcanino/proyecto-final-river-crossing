import threading
from simulation.passenger import Passenger

def test_resident_creation():
    passenger = Passenger(1, "resident")

    assert passenger.passenger_id == 1
    assert passenger.group == "resident"

def test_tourist_creation():
    passenger = Passenger(2, "tourist")

    assert passenger.passenger_id == 2
    assert passenger.group == "tourist"

def test_passenger_arrival(capsys):
    passenger = Passenger(1, "resident")

    passenger.run()

    captured = capsys.readouterr()

    assert captured.out.strip() == (
        "Passenger 1 (resident) has arrived."
    )

def test_passenger_has_thread():
    passenger = Passenger(1, "resident")

    assert isinstance(passenger.thread, threading.Thread)