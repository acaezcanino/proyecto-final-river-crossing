from simulation.synchronization import Dock
from simulation.logger import Logger


def test_four_tourists_form_a_boat():
    dock = Dock(Logger(), board_time=0)
    from simulation.synchronization import Dock
from simulation.logger import Logger


def test_four_tourists_form_a_boat():
    dock = Dock(Logger(), board_time=0)
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Tourist") is True     # the 4th one is the captain
    assert dock.tourists_waiting == 0
    dock.release()                            # the captain releases the mutex