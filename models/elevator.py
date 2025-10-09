from enum import Enum
from dataclasses import dataclass

class Direction(Enum):
    UP=1
    DOWN=-1
    IDLE=0


@dataclass
class ExternalRequest:
    floor:int
    direction:Direction

@dataclass
class InternalRequest:
    elevator_id:int
    dest_floor:int
    