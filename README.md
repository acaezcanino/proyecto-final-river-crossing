# River Crossing: Tourists and Residents

A multithreaded Python simulation of the classic **River Crossing** synchronization problem, from Allen B. Downey's *The Little Book of Semaphores* (section 5.2).

24 passenger threads arrive at a dock in random order and must share a boat under strict rules. The solution uses a **mutex, semaphores and a barrier** so that every boat is valid, no matter how the threads are scheduled.

Built as the final project for **SICI 4029, Operating Systems Fundamentals**, at the University of Puerto Rico at Bayamón.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue) ![Tests](https://img.shields.io/badge/tests-20%20passing-brightgreen) ![Concurrency](https://img.shields.io/badge/topic-concurrency-orange)

---

## The problem

A boat carries passengers across a river. Each passenger is a **tourist** or a **resident**, and each one is an independent thread.

| Rule | |
|---|---|
| The boat leaves with **exactly 4** passengers | |
| Allowed groups | 4 tourists, 4 residents, or 2 + 2 |
| Forbidden group | **3 + 1**, in either direction |
| All 4 passengers of a boat board before anyone from the next boat | |
| Exactly **one** of the 4 (the captain) rows the boat | |

Without synchronization, threads would corrupt the shared counters (race conditions), form invalid boats, or mix passengers from two boats.

---

## Highlights

- **25 concurrent threads:** 24 passengers plus the main thread
- **Classic synchronization primitives:** a mutex, two counting semaphores, a barrier, and locks
- **Monitor design:** the `Dock` class keeps the shared state together with the mechanisms that protect it
- **Defense in depth:** the dock's algorithm prevents invalid boats, and `Boat` validates every crossing again
- **Deadlock-safe:** input validation, a logger with its own lock, and `try/finally` around the critical crossing step
- **20 automated tests** with pytest, including mocks (`unittest.mock.MagicMock`) to test thread logic in isolation
- **Exhaustively verified:** the boat-forming logic was checked against all 3,175,562 possible arrival orders up to 12 + 12, with no failures

---

## How it works

Each passenger thread goes through 5 steps:

```
1. arrive()           Take the mutex and count myself.
2. Boat formed?       If I'm the 4th of my group, or I complete a 2 + 2,
                      I open the boarding gates and become the captain.
                      Otherwise, I release the mutex and wait.
3. board()            Wait at my group's semaphore until I get a permit, then board.
4. wait_all_aboard()  Barrier: wait until all 4 passengers are aboard.
5. Captain only       Cross the river, then release the mutex
                      so the next boat can form.
```

**The key idea:** the captain keeps the mutex until its boat has crossed. While it holds it, no new passenger can be counted and no second boat can form, so boats never mix.

**Why 3 + 1 never happens:** the boarding gates only open as `release(4)` for one group, or `release(2)` for each group. There is no code path that lets 3 + 1 through.

| Primitive | Where | Purpose |
|---|---|---|
| `Semaphore(1)` (mutex) | `Dock.mutex` | One passenger at a time reads and updates the waiting counters |
| `Semaphore(0)` × 2 | `Dock.tourist_sem`, `Dock.resident_sem` | Boarding gates: closed until a valid boat forms |
| `Barrier(4)` | `Dock.barrier` | The captain doesn't row until all 4 have boarded |
| `Lock` | `Dock.boat_lock`, `Logger.lock` | Protect the boat list and keep log lines from mixing |

---

## Sample output

```
[22:08:35] [Tourist-7] Waits at the dock (tourists=1, residents=2)
[22:08:39] [Resident-1] Waits at the dock (tourists=1, residents=3)
[22:08:45] [Tourist-5] Completed the group: 2 Tourists + 2 Residents -> is the CAPTAIN
[22:08:46] [Tourist-5] Boards the boat (1/4)
[22:08:46] [Resident-6] Boards the boat (3/4)
[22:08:46] [Resident-4] Boards the boat (4/4)
[22:08:46] [Tourist-7] Boards the boat (2/4)
[22:08:46] [Tourist-5] Boat is crossing with: Tourist-5, Tourist-7, Resident-6, Resident-4
[22:08:46] [Tourist-5] Crossing #1 completed.
```

- With 1 tourist and 3 residents waiting (a 3 + 1), **no boat leaves**.
- The passenger who completes the 2 + 2 becomes the **captain**.
- The boarding lines print out of order (1, 3, 4, 2): the OS schedules the threads, which shows the concurrency.
- The captain crosses only after all 4 have boarded.

Every run is different, because arrival order and timing are random. The rules always hold.

---

## Project structure

```
proyecto-final-river-crossing/
├── main.py                     # Entry point: validates input, creates shared objects, starts threads
├── simulation/
│   ├── synchronization.py      # Dock: mutex, semaphores, barrier (the core algorithm)
│   ├── passenger.py            # Passenger: one thread per passenger
│   ├── boat.py                 # Boat: validates each group and counts crossings
│   └── logger.py               # Logger: thread-safe, timestamped output with thread names
├── tests/
│   ├── test_synchronization.py
│   ├── test_boat.py
│   ├── test_passenger.py
│   └── test_logger.py
├── docs/
│   └── design.md               # Full technical documentation (in Spanish)
└── requirements.txt
```

---

## Getting started

**Requirements:** Python 3.9 or newer.

```bash
git clone https://github.com/acaezcanino/proyecto-final-river-crossing.git
cd proyecto-final-river-crossing
pip install -r requirements.txt

python main.py            # run the simulation
python -m pytest -v       # run the tests
```

The number of passengers is set by `NUM_TOURISTS` and `NUM_RESIDENTS` at the top of `main.py`. Both must be even, and their sum must be a multiple of 4; otherwise some passengers could never board, so the program rejects the input.

---

## Testing

| Test file | Tests | What it checks |
|---|---|---|
| `test_synchronization.py` | 5 | 4 tourists, 4 residents and 2 + 2 form a boat; 3 + 1 never does, in either direction |
| `test_boat.py` | 6 | Rejects groups of 3, 5, and 3 + 1; counts crossings |
| `test_passenger.py` | 7 | Uses mocks to check that only the captain crosses and releases the mutex |
| `test_logger.py` | 2 | Thread-safe lock and output format |

---

## What I learned

- How race conditions happen, and how a mutex prevents them
- Using semaphores as signals between threads, and barriers as meeting points
- Designing around deadlock: input validation, separate locks, and `try/finally`
- Testing concurrent code: deterministic unit tests, mocks, and exhaustive verification
- Working in a team with Git: feature branches, pull requests, code review, and resolving merge conflicts

---

## Team

| | Role |
|---|---|
| **Alondra Cáez Canino** ([@acaezcanino](https://github.com/acaezcanino)) | Synchronization algorithm (`Dock`) and its tests, technical design document |
| **Kevin G. Rivera Tirado** ([@KevinRivera21](https://github.com/KevinRivera21)) | `Passenger`, `Boat`, `Logger`, `main.py` and their tests |

## Reference

Allen B. Downey, *The Little Book of Semaphores*, section 5.2: River crossing problem.
