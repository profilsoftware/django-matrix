from __future__ import annotations

import pytest
from django.core.exceptions import ValidationError

from django_matrix.fields import MatrixField
from django_matrix.widgets import MatrixWidget


class TestMatrixFieldConstruction:
    def test_rejects_unknown_cell_type(self):
        with pytest.raises(ValueError, match="cell_input_type"):
            MatrixField(cell_input_type="bogus")

    def test_attaches_widget_on_formfield(self):
        field = MatrixField(initial_rows=3, initial_cols=4)
        ff = field.formfield()
        assert isinstance(ff.widget, MatrixWidget)
        assert ff.widget.initial_rows == 3
        assert ff.widget.initial_cols == 4

    def test_deconstruct_preserves_config(self):
        field = MatrixField(
            cell_input_type="text",
            initial_rows=4,
            initial_cols=5,
            min_rows=2,
            max_rows=8,
            min_cols=2,
            max_cols=8,
        )
        _, _, _, kwargs = field.deconstruct()
        assert kwargs["cell_input_type"] == "text"
        assert kwargs["initial_rows"] == 4
        assert kwargs["initial_cols"] == 5
        assert kwargs["min_rows"] == 2
        assert kwargs["max_rows"] == 8
        assert kwargs["min_cols"] == 2
        assert kwargs["max_cols"] == 8
        # Validators are reconstructed from config, not serialised.
        assert "validators" not in kwargs


class TestMatrixFieldValidation:
    def test_accepts_valid_numeric_matrix(self):
        field = MatrixField(min_rows=1, max_rows=5, min_cols=1, max_cols=5)
        field.run_validators([[1, 2], [3, 4]])

    def test_accepts_nulls_for_empty_cells(self):
        field = MatrixField()
        field.run_validators([[None, 1], [2, None]])

    def test_rejects_ragged(self):
        field = MatrixField()
        with pytest.raises(ValidationError):
            field.run_validators([[1, 2], [3]])

    def test_rejects_non_2d(self):
        field = MatrixField()
        with pytest.raises(ValidationError):
            field.run_validators([1, 2, 3])

    def test_rejects_too_many_rows(self):
        field = MatrixField(max_rows=2)
        with pytest.raises(ValidationError):
            field.run_validators([[1], [2], [3]])

    def test_rejects_non_numeric_in_number_mode(self):
        field = MatrixField(cell_input_type="number")
        with pytest.raises(ValidationError):
            field.run_validators([["x", "y"]])

    def test_text_mode_accepts_strings(self):
        field = MatrixField(cell_input_type="text")
        field.run_validators([["a", "b"], ["c", "d"]])
