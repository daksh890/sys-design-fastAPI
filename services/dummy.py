# elevator.py
import threading
import time
import heapq
from datetime import datetime
from typing import Optional
from models import Direction

class Elevator(threading.Thread):
    def __init__(self, eid: int, min_floor: int = 1, max_floor: int = 20, travel_time_per_floor=0.2):
        super().__init__(daemon=True)
        self.eid = eid
        self.current_floor = min_floor
        self.direction = Direction.IDLE
        self.min_floor = min_floor
        self.max_floor = max_floor
        self.travel_time = travel_time_per_floor

        # Heaps for targets:
        self.up_targets = []     # min-heap of floors > current
        self.down_targets = []   # max-heap via negatives for floors < current

        # Sync
        self.lock = threading.Lock()
        self.cond = threading.Condition(self.lock)
        self.running = True

        # Stats / debug
        self.last_active = datetime.utcnow()

    # Thread-safe method to add a target floor
    def add_target(self, floor: int):
        with self.cond:
            if floor == self.current_floor:
                # already here — we can optionally simulate open/close immediately
                # push-and-pop is unnecessary; just wake for immediate processing
                self.cond.notify_all()
                return

            if floor > self.current_floor:
                if floor not in self.up_targets:
                    heapq.heappush(self.up_targets, floor)
            else:
                if -floor not in self.down_targets:
                    # store negative so max-heap behavior (largest floor first)
                    heapq.heappush(self.down_targets, -floor)

            # wake the elevator thread if it's waiting
            self.cond.notify_all()

    def has_targets(self) -> bool:
        return bool(self.up_targets) or bool(self.down_targets)

    def _next_target_in_direction(self, dir: Direction) -> Optional[int]:
        # assumes called under lock
        if dir == Direction.UP and self.up_targets:
            return self.up_targets[0]  # smallest above
        if dir == Direction.DOWN and self.down_targets:
            return -self.down_targets[0]  # largest below
        return None

    def _pop_next_target_in_direction(self, dir: Direction) -> Optional[int]:
        if dir == Direction.UP and self.up_targets:
            return heapq.heappop(self.up_targets)
        if dir == Direction.DOWN and self.down_targets:
            return -heapq.heappop(self.down_targets)
        return None

    def run(self):
        while self.running:
            with self.cond:
                # wait until there is at least one target
                while not self.has_targets() and self.running:
                    self.direction = Direction.IDLE
                    self.cond.wait(timeout=1.0)

                if not self.running:
                    break

                # Decide direction:
                # If currently moving up and have up targets -> continue up.
                # Else if moving down and have down targets -> continue down.
                # Else choose direction with closest target (simple heuristic)
                if self.direction == Direction.UP and self.up_targets:
                    chosen_dir = Direction.UP
                elif self.direction == Direction.DOWN and self.down_targets:
                    chosen_dir = Direction.DOWN
                else:
                    # pick nearest target overall
                    up_target = self.up_targets[0] if self.up_targets else None
                    down_target = -self.down_targets[0] if self.down_targets else None
                    if up_target is None and down_target is None:
                        # no targets (shouldn't reach here)
                        self.direction = Direction.IDLE
                        continue
                    if up_target is None:
                        chosen_dir = Direction.DOWN
                    elif down_target is None:
                        chosen_dir = Direction.UP
                    else:
                        # choose nearer by distance
                        if abs(up_target - self.current_floor) <= abs(down_target - self.current_floor):
                            chosen_dir = Direction.UP
                        else:
                            chosen_dir = Direction.DOWN

                self.direction = chosen_dir
                target = self._next_target_in_direction(chosen_dir)
                # release lock and move toward target
            # End with block: do movement outside lock to allow add_target to run concurrently

            if target is None:
                # nothing to do, loop
                time.sleep(0.05)
                continue

            # Move toward target floor step-by-step
            while self.current_floor != target and self.running:
                step = 1 if target > self.current_floor else -1
                time.sleep(self.travel_time)  # simulate travel time
                self.current_floor += step
                # optional: log position
                print(f"[E{self.eid}] floor {self.current_floor}")

                # quick check: maybe a nearer target appeared in same direction
                with self.lock:
                    # update target if our current target was removed; safe guard
                    pass

            # Arrived: pop the target from the corresponding heap (under lock)
            with self.lock:
                popped = self._pop_next_target_in_direction(self.direction)
                # If popped is None (someone else popped it), that's fine.
                self.last_active = datetime.utcnow()

            # simulate door open/close
            print(f"[E{self.eid}] arrived at {self.current_floor} — doors open")
            time.sleep(0.2)
            print(f"[E{self.eid}] doors closed")

            # loop continues to next target

    def stop(self):
        with self.cond:
            self.running = False
            self.cond.notify_all()
