import pytest
from simulation.boat import Boat


def test_boat_creation():
    boat = Boat()

    assert boat.capacity == 4
    assert boat.passengers == []


def test_board_passenger():
    boat = Boat()

    boat.board(1, "resident")

    assert len(boat.passengers) == 1
    assert boat.passengers[0]["passenger_id"] == 1
    assert boat.passengers[0]["group"] == "resident"


def test_boat_capacity():
    boat = Boat()

    for passenger_id in range(1, 5):
        boat.board(passenger_id, "resident")

    assert len(boat.passengers) == 4

    with pytest.raises(ValueError):
        boat.board(5, "resident")

def test_boat_reset():
    boat = Boat()

    for passenger_id in range(1, 5):
        boat.board(passenger_id, "resident")

    boat.reset()

    assert boat.passengers == []