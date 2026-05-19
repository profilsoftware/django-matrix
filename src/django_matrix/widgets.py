from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any, ClassVar

from django import forms
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

if TYPE_CHECKING:
    from collections.abc import Mapping

    from django.utils.safestring import SafeString

CELL_INPUT_TYPES = ("number", "text")


class MatrixWidget(forms.Widget):
    """Render an editable 2D matrix as an HTML table backed by a hidden JSON input.

    The widget pre-renders the current value as a ``<table>`` and ships a small
    vanilla-JS runtime (via :attr:`Media`) that handles add/remove row/column
    buttons and serialises the table into JSON inside a hidden ``<input>`` on
    form submit.

    Storage is unopinionated: pair the widget with any ``JSONField``-like form
    field. :class:`~django_matrix.fields.MatrixField` wires it together
    with built-in validation for the common case.
    """

    template_name = "django_matrix/widget.html"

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
        attrs: dict[str, Any] | None = None,
    ) -> None:
        if cell_input_type not in CELL_INPUT_TYPES:
            msg = f"cell_input_type must be one of {CELL_INPUT_TYPES!r}, got {cell_input_type!r}"
            raise ValueError(msg)
        _check_bounds("rows", initial_rows, min_rows, max_rows)
        _check_bounds("cols", initial_cols, min_cols, max_cols)
        self.cell_input_type = cell_input_type
        self.initial_rows = initial_rows
        self.initial_cols = initial_cols
        self.min_rows = min_rows
        self.max_rows = max_rows
        self.min_cols = min_cols
        self.max_cols = max_cols
        super().__init__(attrs)

    def value_from_datadict(
        self,
        data: Mapping[str, Any],
        files: Mapping[str, Any],
        name: str,
    ) -> Any:
        # Return the raw JSON-encoded string. JSON parsing is the form field's
        # responsibility (forms.JSONField.to_python handles it).
        return data.get(name)

    def get_context(
        self,
        name: str,
        value: Any,
        attrs: dict[str, Any] | None,
    ) -> dict[str, Any]:
        context = super().get_context(name, value, attrs)
        matrix = self._coerce_matrix(value)
        if matrix is None:
            empty = self._empty_cell()
            matrix = [[empty] * self.initial_cols for _ in range(self.initial_rows)]
        rendered_rows = [
            [self.render_cell(r, c, cell) for c, cell in enumerate(row)]
            for r, row in enumerate(matrix)
        ]
        context["widget"]["matrix_rows"] = rendered_rows
        context["widget"]["json_value"] = json.dumps(matrix)
        context["widget"]["cell_input_type"] = self.cell_input_type
        context["widget"]["data_attrs"] = {
            "data-min-rows": self.min_rows,
            "data-max-rows": "" if self.max_rows is None else self.max_rows,
            "data-min-cols": self.min_cols,
            "data-max-cols": "" if self.max_cols is None else self.max_cols,
            "data-cell-type": self.cell_input_type,
        }
        context["widget"]["labels"] = {
            "add_row": _("Add row"),
            "remove_row": _("Remove row"),
            "add_col": _("Add column"),
            "remove_col": _("Remove column"),
        }
        return context

    def render_cell(self, row_idx: int, col_idx: int, value: Any) -> SafeString:
        """Return the inner HTML for a single cell. Subclass to customise."""
        display = "" if value is None else value
        return format_html(
            '<input type="{}" class="dm-matrix__cell" value="{}">',
            self.cell_input_type,
            display,
        )

    def _coerce_matrix(self, value: Any) -> list[list[Any]] | None:
        if value in (None, ""):
            return None
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                return None
        if not isinstance(value, list) or not all(isinstance(row, list) for row in value):
            return None
        if not value:
            return None
        return value

    def _empty_cell(self) -> Any:
        return None if self.cell_input_type == "number" else ""

    class Media:
        js: ClassVar = ["django_matrix/js/matrix_widget.js"]
        css: ClassVar = {"all": ["django_matrix/css/matrix_widget.css"]}


def _check_bounds(label: str, initial: int, lo: int, hi: int | None) -> None:
    if initial < lo:
        msg = f"initial_{label}={initial} cannot be less than min_{label}={lo}"
        raise ValueError(msg)
    if hi is not None and initial > hi:
        msg = f"initial_{label}={initial} cannot be greater than max_{label}={hi}"
        raise ValueError(msg)
    if hi is not None and lo > hi:
        msg = f"min_{label}={lo} cannot be greater than max_{label}={hi}"
        raise ValueError(msg)
