from simulation.logger import Logger


def test_logger_creation():
    logger = Logger()

    assert logger.lock is not None


def test_logger_output(capsys):
    logger = Logger()

    logger.log_event("Passenger arrived.")

    captured = capsys.readouterr()

    assert "Passenger arrived." in captured.out
    assert "[" in captured.out
    assert "]" in captured.out