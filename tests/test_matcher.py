from carved_sigil.domain.entities import SymbolVariant
from carved_sigil.domain.vectors import Point, VectorRepresentation
from carved_sigil.recognition.matcher import symmetric_chamfer_distance


def vector(points):
    return VectorRepresentation(strokes=[[Point(x=x, y=y) for x, y in points]])


def test_distance_is_zero_for_translation_and_scale_equivalent_vectors():
    original = vector([(0, 0), (1, 0), (1, 1)])
    transformed = vector([(10, 20), (12, 20), (12, 22)])
    assert symmetric_chamfer_distance(original, transformed) < 1e-12


def test_different_shapes_have_positive_distance():
    triangle = vector([(0, 0), (1, 0), (0.5, 1)])
    line = vector([(0, 0), (1, 0), (2, 0)])
    assert symmetric_chamfer_distance(triangle, line) > 0
