from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RectangleTarget:
    x: int
    y: int
    width: int
    height: int

    @property
    def rect(self) -> tuple[int, int, int, int]:
        return (self.x, self.y, self.width, self.height)


@dataclass(frozen=True)
class CubeTarget:
    x: float
    y: float
    z: float
    scale_x: float
    scale_y: float
    scale_z: float

    @property
    def center(self) -> tuple[float, float, float]:
        return (self.x, self.y, self.z)

    @property
    def scale(self) -> tuple[float, float, float]:
        return (self.scale_x, self.scale_y, self.scale_z)
