from __future__ import annotations

import json

import pytest

from django_matrix.widgets import MatrixWidget


class TestMatrixWidgetConfig:
    def test_default_constructor(self):
        widget = MatrixWidget()
        assert widget.cell_input_type == "number"
        assert widget.initial_rows == 2
        assert widget.initial_cols == 2

    def test_rejects_unknown_cell_type(self):
        with pytest.raises(ValueError, match="cell_input_type"):
            MatrixWidget(cell_input_type="bogus")

    def test_rejects_initial_below_min(self):
        with pytest.raises(ValueError, match="initial_rows"):
            MatrixWidget(initial_rows=1, min_rows=2)

    def test_rejects_initial_above_max(self):
        with pytest.raises(ValueError, match="initial_cols"):
            MatrixWidget(initial_cols=10, max_cols=5)

    def test_rejects_inverted_bounds(self):
        with pytest.raises(ValueError, match="min_rows"):
            MatrixWidget(initial_rows=3, min_rows=5, max_rows=2)


class TestMatrixWidgetRender:
    def test_renders_wrapper_div_with_data_attrs(self):
        widget = MatrixWidget(min_rows=1, max_rows=4, min_cols=2, max_cols=8)
        html = widget.render("grid", None)
        assert 'class="dm-matrix"' in html
        assert 'data-name="grid"' in html
        assert 'data-min-rows="1"' in html
        assert 'data-max-rows="4"' in html
        assert 'data-min-cols="2"' in html
        assert 'data-max-cols="8"' in html
        assert 'data-cell-type="number"' in html

    def test_unbounded_max_renders_empty_attr(self):
        widget = MatrixWidget(max_rows=None, max_cols=None)
        html = widget.render("grid", None)
        assert 'data-max-rows=""' in html
        assert 'data-max-cols=""' in html

    def test_renders_initial_grid_when_no_value(self):
        widget = MatrixWidget(initial_rows=3, initial_cols=2)
        html = widget.render("grid", None)
        # 3 rows
        assert html.count("<tr") == 3
        # 3 * 2 = 6 cell wrappers
        assert html.count('class="dm-matrix__cell-wrap"') == 6
        # Hidden value starts as an empty 3x2 grid of nulls.
        assert "[[null, null], [null, null], [null, null]]" in html

    def test_renders_provided_value(self):
        widget = MatrixWidget(initial_rows=1, initial_cols=1)
        html = widget.render("grid", [[1, 2, 3], [4, 5, 6]])
        assert html.count("<tr") == 2
        assert html.count('class="dm-matrix__cell-wrap"') == 6
        assert 'value="1"' in html
        assert 'value="6"' in html
        assert json.dumps([[1, 2, 3], [4, 5, 6]]) in html

    def test_renders_string_value_as_json_decoded(self):
        widget = MatrixWidget()
        # Mimics how forms.JSONField hands back stored data.
        html = widget.render("grid", "[[7, 8]]")
        assert html.count("<tr") == 1
        assert 'value="7"' in html

    def test_renders_text_cells(self):
        widget = MatrixWidget(cell_input_type="text")
        html = widget.render("grid", [["a", "b"]])
        assert 'type="text"' in html
        assert 'data-cell-type="text"' in html

    def test_hidden_input_uses_field_name(self):
        widget = MatrixWidget()
        html = widget.render("custom_name", [[1]])
        assert 'name="custom_name"' in html
        assert 'data-role="matrix-value"' in html


class TestValueFromDatadict:
    def test_returns_raw_string_unchanged(self):
        widget = MatrixWidget()
        data = {"grid": "[[1, 2], [3, 4]]"}
        assert widget.value_from_datadict(data, {}, "grid") == "[[1, 2], [3, 4]]"

    def test_missing_key_returns_none(self):
        widget = MatrixWidget()
        assert widget.value_from_datadict({}, {}, "grid") is None
