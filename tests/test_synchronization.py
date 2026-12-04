from simulation.synchronization import Dock
from simulation.logger import Logger


def test_four_tourists():
    dock = Dock(Logger(), board_time=0)
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Tourist") is True     # the 4th one is the captain
    assert dock.tourists_waiting == 0
    dock.release()                            # the captain releases the mutex


def test_four_residents():
    dock = Dock(Logger(), board_time=0)
    assert dock.arrive("Resident") is False
    assert dock.arrive("Resident") is False
    assert dock.arrive("Resident") is False
    assert dock.arrive("Resident") is True    # the 4th one is the captain
    assert dock.residents_waiting == 0
    dock.release()


def test_two_plus_two():
    dock = Dock(Logger(), board_time=0)
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Resident") is False
    assert dock.arrive("Resident") is True    # completes the 2 + 2
    assert dock.tourists_waiting == 0
    assert dock.residents_waiting == 0
    dock.release()


def test_three_tourists_one_resident():
    dock = Dock(Logger(), board_time=0)
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Tourist") is False
    assert dock.arrive("Resident") is False   # 3 + 1 is not allowed
    assert dock.tourists_waiting == 3
    assert dock.residents_waiting == 1
    # no release(): there is no captain, so nobody kept the mutex


def test_three_residents_one_tourist():
    dock = Dock(Logger(), board_time=0)
    assert dock.arrive("Resident") is False
    assert dock.arrive("Resident") is False
    assert dock.arrive("Resident") is False
    assert dock.arrive("Tourist") is False    # 1 + 3 is not allowed either
    assert dock.residents_waiting == 3
    assert dock.tourists_waiting == 1