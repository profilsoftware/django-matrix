from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.db import models

from django_matrix.validators import (
    MatrixBoundsValidator,
    NumericCellsValidator,
    RectangularMatrixValidator,
)
from django_matrix.widgets import CELL_INPUT_TYPES, MatrixWidget

if TYPE_CHECKING:
    from collections.abc import Sequence

    from django.forms import ChoiceField
    from django.forms import Field as FormField


class MatrixField(models.JSONField):
    """A ``JSONField`` storing a rectangular 2D matrix, edited via :class:`MatrixWidget`.

    Adds validators for shape, dimension bounds, and (when
    ``cell_input_type='number'``) numeric cell coercion. Pass any standard
    ``JSONField`` kwarg through (``null``, ``blank``, ``default``, ...).
    """

    description = "A rectangular 2D matrix stored as JSON."

    def __init__(
        self,
        *,
        cell_input_type: str = "number",
        initial_rows: int = 2,
        initial_cols: int = 2,
        min_rows: int = 1,
        max_rows: int | None = None,
        min_cols: int = 1,
        max_cols: int | None = None,
        **kwargs: Any,
    ) -> None:
        if cell_input_type not in CELL_INPUT_TYPES:
            msg = f"cell_input_type must be one of {CELL_INPUT_TYPES!r}, got {cell_input_type!r}"
            raise ValueError(msg)
        self.cell_input_type = cell_input_type
        self.initial_rows = initial_rows
        self.initial_cols = initial_cols
        self.min_rows = min_rows
        self.max_rows = max_rows
        self.min_cols = min_cols
        self.max_cols = max_cols

        user_validators = list(kwargs.pop("validators", []))
        kwargs["validators"] = [
            RectangularMatrixValidator(),
            MatrixBoundsValidator(
                min_rows=min_rows,
                max_rows=max_rows,
                min_cols=min_cols,
                max_cols=max_cols,
            ),
            *([NumericCellsValidator(allow_none=True)] if cell_input_type == "number" else []),
            *user_validators,
        ]
        super().__init__(**kwargs)

    def deconstruct(self) -> tuple[str, str, Sequence[Any], dict[str, Any]]:
        name, path, args, kwargs = super().deconstruct()
        kwargs["cell_input_type"] = self.cell_input_type
        kwargs["initial_rows"] = self.initial_rows
        kwargs["initial_cols"] = self.initial_cols
        kwargs["min_rows"] = self.min_rows
        kwargs["max_rows"] = self.max_rows
        kwargs["min_cols"] = self.min_cols
        kwargs["max_cols"] = self.max_cols
        # Validators are reconstructed in __init__; don't persist them again.
        kwargs.pop("validators", None)
        return name, path, args, kwargs

    def formfield(
        self,
        form_class: type[FormField] | None = None,
        choices_form_class: type[ChoiceField] | None = None,
        **kwargs: Any,
    ) -> FormField | None:
        defaults: dict[str, Any] = {
            "widget": MatrixWidget(
                cell_input_type=self.cell_input_type,
                initial_rows=self.initial_rows,
                initial_cols=self.initial_cols,
                min_rows=self.min_rows,
                max_rows=self.max_rows,
                min_cols=self.min_cols,
                max_cols=self.max_cols,
            ),
        }
        # Only forward form_class / choices_form_class when set; otherwise
        # JSONField's own default (forms.JSONField) would be overridden with
        # None and the form field would fall back to CharField.
        if form_class is not None:
            defaults["form_class"] = form_class
        if choices_form_class is not None:
            defaults["choices_form_class"] = choices_form_class
        defaults.update(kwargs)
        return super().formfield(**defaults)
