from dataclasses import dataclass


@dataclass
class Camera:
    id: int
    name: str
    url: str
    position: int = 0
