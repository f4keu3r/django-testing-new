from http import HTTPStatus

import pytest


COMMENT_URLS = ['edit', 'delete']


@pytest.mark.parametrize(
    'url_name',
    ['home', 'detail', 'login', 'signup'],
)
def test_public_pages_are_available(
    client, news, urls_for_tests, url_name,
):
    response = client.get(urls_for_tests[url_name])

    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize('url_name', COMMENT_URLS)
def test_author_can_access_own_comment(
    author_client, comment, urls_for_tests, url_name,
):
    response = author_client.get(urls_for_tests[url_name])

    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize('url_name', COMMENT_URLS)
def test_reader_cannot_access_others_comment(
    reader_client, comment, urls_for_tests, url_name
):
    response = reader_client.get(urls_for_tests[url_name])

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize('url_name', COMMENT_URLS)
def test_anonymous_redirected_to_login(
    client, comment, urls_for_tests, url_name,
):
    url = urls_for_tests[url_name]

    response = client.get(url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(urls_for_tests['login'])
    assert f'next={url}' in response.url


def test_logout_clears_session(
        author_client, urls_for_tests,
):
    assert '_auth_user_id' in author_client.session
    response = author_client.post(urls_for_tests['logout'])

    assert response.status_code == HTTPStatus.OK
    assert '_auth_user_id' not in author_client.session
