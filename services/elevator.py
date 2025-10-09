import threading
from models.elevator import Direction
from typing import Optional
import time
class Elevator(threading.Thread):
   def __init__(self, id:int, min_floor:int=1, max_floor:int=20):
      super().__init__(daemon=True)
      
      self.id=id
      self.current_floor=min_floor
      self.direction=Direction.IDLE
      self.up_targets = []
      self.down_targets = []
      self.lock = threading.Lock()
      self.cond = threading.Condition(self.lock)
      self.running = True
   def add_target(self, floor:int):
      with self.cond:
         if floor > self.current_floor:
            self.up_targets.append(floor)
         elif floor < self.current_floor:
            self.down_targets.append(floor)
         else:
            self.cond.notify_all()

   def has_targets(self) -> bool:
      return bool(self.up_targets) or bool(self.down_targets)
   
   def next_target(self) -> Optional[int]:
      with self.cond:
         if self.direction == Direction.UP and self.up_targets:
            return min(self.up_targets)
         elif self.direction == Direction.DOWN and self.down_targets:
            return max(self.down_targets)
         # If idle or no targets in current direction
         if self.up_targets and self.down_targets:
            # pick closest floor
            up_closest = min(self.up_targets)
            down_closest = max(self.down_targets)
            if abs(self.current_floor - up_closest) <= abs(self.current_floor - down_closest):
               return up_closest
            else:
               return down_closest
         elif self.up_targets:
            return min(self.up_targets)
         elif self.down_targets:
            return max(self.down_targets)
         else:
            return None
   
   def run(self):
      while self.running:
         with self.cond:
               # Wait until there are targets
               while not self.has_targets() and self.running:
                  self.direction = Direction.IDLE
                  self.cond.wait(timeout=1.0)
               if not self.running:
                  break

               # Decide direction if idle
               if self.direction == Direction.IDLE:
                  if self.up_targets:
                     self.direction = Direction.UP
                  elif self.down_targets:
                     self.direction = Direction.DOWN

               # Get the next target
               target = self.next_target()
               if target is None:
                  continue  # just in case

         # Move toward the target one floor at a time
         while self.current_floor != target and self.running:
               if self.current_floor < target:
                  self.current_floor += 1
                  self.direction = Direction.UP
               elif self.current_floor > target:
                  self.current_floor -= 1
                  self.direction = Direction.DOWN

               print(f"Elevator {self.id} at floor {self.current_floor}, direction {self.direction}")

               # Simulate time to move one floor
               time.sleep(1)

         # Reached target floor
         with self.cond:
               if self.direction == Direction.UP and target in self.up_targets:
                  self.up_targets.remove(target)
               elif self.direction == Direction.DOWN and target in self.down_targets:
                  self.down_targets.remove(target)

               # Decide next direction
               if not self.up_targets and self.down_targets:
                  self.direction = Direction.DOWN
               elif not self.down_targets and self.up_targets:
                  self.direction = Direction.UP
               elif not self.has_targets():
                  self.direction = Direction.IDLE
