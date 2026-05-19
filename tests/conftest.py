from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model


@pytest.fixture
def admin_user(db):
    User = get_user_model()
    return User.objects.create_superuser(
        username="root",
        email="root@example.com",
        password="root-pw",
    )


@pytest.fixture
def admin_client(client, admin_user):
    client.force_login(admin_user)
    return client
