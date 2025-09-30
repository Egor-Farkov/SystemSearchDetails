import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.fixture
def user_data():
    return {
        "email": "test@example.com",
        "password": "testpass123",
        "first_name": "John",
        "last_name": "Doe",
    }


@pytest.fixture
def create_user(user_data):
    def make_user(**kwargs):
        data = user_data.copy()
        data.update(kwargs)
        return User.objects.create_user(**data)

    return make_user


@pytest.fixture
def authenticated_client(client, create_user):
    user = create_user()
    client.force_login(user)
    return client
