"""Serializable vector geometry used to represent a sigil.

Coordinates are expressed in an arbitrary two-dimensional coordinate system.
A vector consists of one or more strokes; each stroke is an ordered list of points.
"""

from __future__ import annotations

from math import hypot
from typing import Annotated

from pydantic import BaseModel, Field, model_validator

Coordinate = Annotated[float, Field(ge=-1_000_000, le=1_000_000)]


class Point(BaseModel):
    x: Coordinate
    y: Coordinate


class VectorRepresentation(BaseModel):
    format_version: int = Field(default=1, ge=1)
    strokes: list[list[Point]] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_strokes(self) -> "VectorRepresentation":
        if any(len(stroke) < 2 for stroke in self.strokes):
            raise ValueError("Every stroke must contain at least two points")
        return self

    def all_points(self) -> list[Point]:
        return [point for stroke in self.strokes for point in stroke]


def normalized_points(vector: VectorRepresentation) -> list[tuple[float, float]]:
    """Return a translation- and scale-normalized point cloud.

    This baseline deliberately does not compensate for rotation or perspective.
    Those transformations will be evaluated and added in later recognition milestones.
    """
    points = vector.all_points()
    center_x = sum(point.x for point in points) / len(points)
    center_y = sum(point.y for point in points) / len(points)
    centered = [(point.x - center_x, point.y - center_y) for point in points]
    scale = max((hypot(x, y) for x, y in centered), default=0.0)
    if scale == 0:
        return [(0.0, 0.0) for _ in centered]
    return [(x / scale, y / scale) for x, y in centered]
