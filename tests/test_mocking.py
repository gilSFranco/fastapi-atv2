import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Test Client Fixture"""
    return TestClient(app)


@pytest.fixture
def mock_posts_list():
    """Fixture with a list of mocked posts"""
    return [
        {
            "userId": 1,
            "id": 1,
            "title": "Post de Teste 1",
            "body": "Conteúdo do post 1",
        },
        {
            "userId": 1,
            "id": 2,
            "title": "Post de Teste 2",
            "body": "Conteúdo do post 2",
        },
    ]


@pytest.fixture
def mock_single_post():
    """Fixture with a single mocked post"""
    return {
        "userId": 1,
        "id": 1,
        "title": "Post de Teste",
        "body": "Conteúdo do post de teste",
    }


@pytest.fixture
def mock_new_post():
    """Fixture with data to create a new post"""
    return {"userId": 1, "title": "Novo Post", "body": "Conteúdo do novo post"}


@pytest.fixture
def mock_created_post():
    """Fixture with post created (includes ID)"""
    return {
        "userId": 1,
        "id": 101,
        "title": "Novo Post",
        "body": "Conteúdo do novo post",
    }


@pytest.fixture
def mock_invalid_post():
    """Fixture with invalid data"""
    return {"userId": 1, "title": "", "body": "Conteúdo"}


@pytest.fixture
def mock_requests_success(mocker):
    def _mock(data, status_code=200):
        mock_response = mocker.Mock()
        mock_response.status_code = status_code
        mock_response.json.return_value = data
        mocker.patch("requests.get", return_value=mock_response)
        return mock_response

    return _mock


@pytest.fixture
def mock_requests_error(mocker):
    def _mock(status_code=500):
        mock_response = mocker.Mock()
        mock_response.status_code = status_code
        mocker.patch("requests.get", return_value=mock_response)
        return mock_response

    return _mock


def test_should_return_status_code_200_when_listing_all_posts(
    client, mock_requests_success, mock_posts_list
):
    mock_requests_success(mock_posts_list)

    response = client.get("/posts?limit=5")

    assert response.status_code == 200
    assert response.json() == mock_posts_list
    assert len(response.json()) == 2


def test_should_return_status_code_500_when_listing_all_post(
    client, mock_requests_error
):
    mock_requests_error(status_code=500)

    response = client.get("/posts")

    assert response.status_code == 500


def test_should_return_status_code_200_when_getting_post_by_id(
    client, mock_requests_success, mock_single_post
):
    mock_requests_success(mock_single_post)

    response = client.get("/posts/1")

    assert response.status_code == 200
    assert response.json() == mock_single_post
    assert response.json()["id"] == 1


def test_should_return_status_code_404_when_post_not_found(
    client, mock_requests_error
):
    mock_requests_error(status_code=404)

    response = client.get("/posts/9999")

    assert response.status_code == 404
    assert response.json()["detail"].lower() == "post not found."


def test_should_return_status_code_201_when_creating_post(
    client, mock_requests_success, mock_new_post, mock_created_post
):
    mock_requests_success(mock_created_post, status_code=201)

    response = client.post("/posts", json=mock_new_post)

    assert response.status_code == 201
    assert response.json()["userId"] == 1
    assert response.json()["id"] == 101
    assert response.json()["title"] == "Novo Post"
    assert response.json()["body"] == "Conteúdo do novo post"


def test_should_return_status_code_400_when_title_or_body_is_empty(
    client, mock_requests_error, mock_invalid_post
):
    mock_requests_error(status_code=400)

    response = client.post("/posts", json=mock_invalid_post)

    assert response.status_code == 400
    assert (
        response.json()["detail"].lower()
        == "the title and body cannot be empty."
    )
