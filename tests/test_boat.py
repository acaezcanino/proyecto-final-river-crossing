
import pytest
from simulation.boat import Boat


def test_boat_creation():
    boat = Boat()

    assert boat.capacity == 4
    assert boat.crossing_count == 0


def test_boat_crossing():
    boat = Boat()
    passengers = ["P1", "P2", "P3", "P4"]

    boat.cross(passengers)

    assert boat.crossing_count == 1


def test_boat_rejects_incomplete_group():
    boat = Boat()
    passengers = ["P1", "P2", "P3"]

    with pytest.raises(ValueError):
        boat.cross(passengers)


def test_boat_rejects_oversized_group():
    boat = Boat()
    passengers = ["P1", "P2", "P3", "P4", "P5"]

    with pytest.raises(ValueError):
        boat.cross(passengers)


def test_multiple_crossings():
    boat = Boat()
    passengers = ["P1", "P2", "P3", "P4"]

    boat.cross(passengers)
    boat.cross(passengers)

    assert boat.crossing_count == 2
