from dataclasses import dataclass, field
from typing import Literal


ZoneType = Literal["normal", "blocked", "restricted", "priority"]


@dataclass
class Zone:
    name: str
    x: int
    y: int
    zone_type: ZoneType = "normal"
    color: str = "none"
    max_drones: int = 1


@dataclass
class Connection:
    zone1: str
    zone2: str
    max_link_capacity: int = 1


@dataclass
class Graph:
    nb_drones: int
    start: str
    end: str
    zones: dict[str, Zone] = field(default_factory=dict)
    connections: list[Connection] = field(default_factory=list)
    adj: dict[str, list[Connection]] = field(default_factory=dict)

