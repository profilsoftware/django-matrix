from __future__ import annotations

import pytest
from django.core.exceptions import ValidationError

from django_matrix.validators import (
    MatrixBoundsValidator,
    NumericCellsValidator,
    RectangularMatrixValidator,
)


class TestRectangularMatrixValidator:
    def test_accepts_none(self):
        RectangularMatrixValidator()(None)

    def test_accepts_empty_list(self):
        RectangularMatrixValidator()([])

    def test_accepts_rectangular(self):
        RectangularMatrixValidator()([[1, 2], [3, 4], [5, 6]])

    def test_rejects_scalar(self):
        with pytest.raises(ValidationError):
            RectangularMatrixValidator()(42)

    def test_rejects_flat_list(self):
        with pytest.raises(ValidationError):
            RectangularMatrixValidator()([1, 2, 3])

    def test_rejects_ragged(self):
        with pytest.raises(ValidationError):
            RectangularMatrixValidator()([[1, 2], [3]])


class TestMatrixBoundsValidator:
    def test_accepts_within_bounds(self):
        MatrixBoundsValidator(min_rows=1, max_rows=3, min_cols=1, max_cols=3)([[1, 2]])

    def test_rejects_too_few_rows(self):
        with pytest.raises(ValidationError):
            MatrixBoundsValidator(min_rows=2)([[1, 2]])

    def test_rejects_too_many_rows(self):
        with pytest.raises(ValidationError):
            MatrixBoundsValidator(max_rows=1)([[1], [2]])

    def test_rejects_too_few_cols(self):
        with pytest.raises(ValidationError):
            MatrixBoundsValidator(min_cols=2)([[1]])

    def test_rejects_too_many_cols(self):
        with pytest.raises(ValidationError):
            MatrixBoundsValidator(max_cols=1)([[1, 2]])

    def test_no_max_means_unbounded(self):
        MatrixBoundsValidator(min_rows=1, max_rows=None, min_cols=1, max_cols=None)(
            [[1] * 100] * 100,
        )


class TestNumericCellsValidator:
    def test_accepts_ints_and_floats(self):
        NumericCellsValidator()([[1, 2.5], [3, 4]])

    def test_accepts_none_by_default(self):
        NumericCellsValidator()([[1, None], [None, 4]])

    def test_rejects_none_when_disallowed(self):
        with pytest.raises(ValidationError):
            NumericCellsValidator(allow_none=False)([[1, None]])

    def test_rejects_string_cells(self):
        with pytest.raises(ValidationError):
            NumericCellsValidator()([["1", "2"]])

    def test_rejects_bool_cells(self):
        with pytest.raises(ValidationError):
            NumericCellsValidator()([[True, False]])
