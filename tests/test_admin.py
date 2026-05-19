from __future__ import annotations

import json

import pytest
from django.urls import reverse

from tests.testapp.models import Sheet


@pytest.mark.django_db
class TestSheetAdmin:
    def test_add_view_renders_widget(self, admin_client):
        url = reverse("admin:testapp_sheet_add")
        response = admin_client.get(url)
        assert response.status_code == 200
        body = response.content.decode()
        assert 'class="dm-matrix"' in body
        assert 'data-cell-type="number"' in body
        assert 'data-min-rows="1"' in body
        assert 'data-max-rows="10"' in body
        # Initial 2x3 grid is pre-rendered.
        assert body.count('class="dm-matrix__cell-wrap"') == 6

    def test_post_creates_sheet_with_matrix(self, admin_client):
        url = reverse("admin:testapp_sheet_add")
        payload = {
            "name": "Pricing",
            "grid": json.dumps([[0, 100, 200], [50, 60, 70]]),
        }
        response = admin_client.post(url, payload, follow=True)
        assert response.status_code == 200, response.content[:500]
        sheet = Sheet.objects.get()
        assert sheet.name == "Pricing"
        assert sheet.grid == [[0, 100, 200], [50, 60, 70]]

    def test_post_rejects_ragged_matrix(self, admin_client):
        url = reverse("admin:testapp_sheet_add")
        payload = {
            "name": "Bad",
            "grid": json.dumps([[1, 2], [3]]),
        }
        response = admin_client.post(url, payload)
        # Form re-renders with errors; row not created.
        assert response.status_code == 200
        assert Sheet.objects.count() == 0

    def test_change_view_rehydrates_value(self, admin_client):
        sheet = Sheet.objects.create(name="Hydrate me", grid=[[7, 8], [9, 10]])
        url = reverse("admin:testapp_sheet_change", args=[sheet.pk])
        response = admin_client.get(url)
        assert response.status_code == 200
        body = response.content.decode()
        assert 'value="7"' in body
        assert 'value="10"' in body
        assert "[[7, 8], [9, 10]]" in body
