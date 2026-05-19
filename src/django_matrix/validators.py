from __future__ import annotations

from typing import Any

from django.core.exceptions import ValidationError
from django.utils.deconstruct import deconstructible
from django.utils.translation import gettext_lazy as _


@deconstructible
class RectangularMatrixValidator:
    """Reject values that are not a list-of-lists with equal-length rows.

    ``None`` and empty matrices ``[]`` are accepted (no rows to compare).
    """

    message_not_2d = _("Value must be a 2D list (list of lists).")
    message_ragged = _("All rows must have the same length.")

    def __call__(self, value: Any) -> None:
        if value is None or value == []:
            return
        if not isinstance(value, list) or not all(isinstance(row, list) for row in value):
            raise ValidationError(self.message_not_2d, code="not_2d")
        widths = {len(row) for row in value}
        if len(widths) > 1:
            raise ValidationError(self.message_ragged, code="ragged")

    def __eq__(self, other: object) -> bool:
        return isinstance(other, RectangularMatrixValidator)


@deconstructible
class MatrixBoundsValidator:
    """Enforce min/max row and column counts.

    Assumes the value has already passed :class:`RectangularMatrixValidator` -
    only checks dimensions, not shape.
    """

    def __init__(
        self,
        *,
        min_rows: int = 1,
        max_rows: int | None = None,
        min_cols: int = 1,
        max_cols: int | None = None,
    ) -> None:
        self.min_rows = min_rows
        self.max_rows = max_rows
        self.min_cols = min_cols
        self.max_cols = max_cols

    def __call__(self, value: Any) -> None:
        if value is None:
            return
        # Defensive: shape errors are RectangularMatrixValidator's job. Skip
        # silently here so Django can collect both error sets without crashing.
        if not isinstance(value, list) or not all(isinstance(row, list) for row in value):
            return
        rows = len(value)
        cols = len(value[0]) if rows else 0
        if rows < self.min_rows:
            raise ValidationError(
                _("Matrix must have at least %(min)d row(s); got %(got)d.")
                % {"min": self.min_rows, "got": rows},
                code="too_few_rows",
            )
        if self.max_rows is not None and rows > self.max_rows:
            raise ValidationError(
                _("Matrix must have at most %(max)d row(s); got %(got)d.")
                % {"max": self.max_rows, "got": rows},
                code="too_many_rows",
            )
        if rows and cols < self.min_cols:
            raise ValidationError(
                _("Matrix must have at least %(min)d column(s); got %(got)d.")
                % {"min": self.min_cols, "got": cols},
                code="too_few_cols",
            )
        if rows and self.max_cols is not None and cols > self.max_cols:
            raise ValidationError(
                _("Matrix must have at most %(max)d column(s); got %(got)d.")
                % {"max": self.max_cols, "got": cols},
                code="too_many_cols",
            )

    def __eq__(self, other: object) -> bool:
        return (
            isinstance(other, MatrixBoundsValidator)
            and self.min_rows == other.min_rows
            and self.max_rows == other.max_rows
            and self.min_cols == other.min_cols
            and self.max_cols == other.max_cols
        )


@deconstructible
class NumericCellsValidator:
    """Ensure every cell is numeric (or ``None`` if ``allow_none=True``).

    Coercion is not performed - the value is left as-is. Use only for
    validation; transform separately when storing.
    """

    message = _("All cells must be numeric.")

    def __init__(self, *, allow_none: bool = True) -> None:
        self.allow_none = allow_none

    def __call__(self, value: Any) -> None:
        if value is None:
            return
        # Shape problems are RectangularMatrixValidator's concern.
        if not isinstance(value, list) or not all(isinstance(row, list) for row in value):
            return
        for row in value:
            for cell in row:
                if cell is None:
                    if not self.allow_none:
                        raise ValidationError(self.message, code="not_numeric")
                    continue
                if isinstance(cell, bool) or not isinstance(cell, (int, float)):
                    raise ValidationError(self.message, code="not_numeric")

    def __eq__(self, other: object) -> bool:
        return isinstance(other, NumericCellsValidator) and self.allow_none == other.allow_none
