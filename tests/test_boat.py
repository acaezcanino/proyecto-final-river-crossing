import pytest
from simulation.boat import Boat
from simulation.logger import Logger


def create_boat():
    """Create a Boat with its Logger dependency."""
    logger = Logger()
    return Boat(logger)


def test_boat_creation():
    boat = create_boat()

    assert boat.capacity == 4
    assert boat.crossing_count == 0


def test_boat_crossing():
    boat = create_boat()
    passengers = [
        "Resident-1",
        "Resident-2",
        "Tourist-1",
        "Tourist-2"
    ]

    boat.cross(passengers)

    assert boat.crossing_count == 1


def test_boat_rejects_incomplete_group():
    boat = create_boat()
    passengers = ["Resident-1", "Resident-2", "Resident-3"]

    with pytest.raises(ValueError):
        boat.cross(passengers)


def test_boat_rejects_oversized_group():
    boat = create_boat()
    passengers = [
        "Resident-1",
        "Resident-2",
        "Resident-3",
        "Resident-4",
        "Resident-5"
    ]

    with pytest.raises(ValueError):
        boat.cross(passengers)


def test_boat_rejects_invalid_composition():
    boat = create_boat()
    passengers = [
        "Tourist-1",
        "Tourist-2",
        "Tourist-3",
        "Resident-1"
    ]

    with pytest.raises(ValueError):
        boat.cross(passengers)


def test_multiple_crossings():
    boat = create_boat()
    passengers = [
        "Tourist-1",
        "Tourist-2",
        "Resident-1",
        "Resident-2"
    ]

    boat.cross(passengers)
    boat.cross(passengers)

    assert boat.crossing_count == 2