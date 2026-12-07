import threading
from unittest.mock import MagicMock

from simulation.passenger import Passenger


def create_passenger(passenger_id, group):
    """Create a passenger with mocked dependencies."""
    dock = MagicMock()
    boat = MagicMock()
    logger = MagicMock()

    passenger = Passenger(passenger_id, group, dock, boat, logger)

    return passenger, dock, boat, logger


def test_resident_creation():
    passenger, _, _, _ = create_passenger(1, "Resident")

    assert passenger.passenger_id == 1
    assert passenger.group == "Resident"


def test_tourist_creation():
    passenger, _, _, _ = create_passenger(2, "Tourist")

    assert passenger.passenger_id == 2
    assert passenger.group == "Tourist"


def test_passenger_arrival():
    passenger, dock, _, logger = create_passenger(1, "Resident")
    dock.arrive.return_value = False

    passenger.run()

    logger.log_event.assert_called_once_with(
        "Passenger 1 (Resident) has arrived."
    )
    dock.arrive.assert_called_once_with("Resident")


def test_passenger_has_thread():
    passenger, _, _, _ = create_passenger(1, "Resident")

    assert isinstance(passenger.thread, threading.Thread)


def test_passenger_thread_has_name():
    passenger, _, _, _ = create_passenger(1, "Resident")

    assert passenger.thread.name == "Resident-1"


def test_captain_initiates_crossing():
    passenger, dock, boat, _ = create_passenger(1, "Resident")
    dock.arrive.return_value = True

    passengers = [
        "Resident-1",
        "Resident-2",
        "Tourist-1",
        "Tourist-2"
    ]
    dock.take_passenger_list.return_value = passengers

    passenger.run()

    dock.take_passenger_list.assert_called_once()
    boat.cross.assert_called_once_with(passengers)
    dock.release.assert_called_once()


def test_non_captain_does_not_initiate_crossing():
    passenger, dock, boat, _ = create_passenger(2, "Resident")
    dock.arrive.return_value = False

    passenger.run()

    dock.take_passenger_list.assert_not_called()
    boat.cross.assert_not_called()
    dock.release.assert_not_called()
