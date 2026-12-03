from http import HTTPStatus

import pytest


COMMENT_URL_FIXTURES = ('edit_url', 'delete_url')


def test_anonymous_redirected_to_login(
    client, comment, login_url, request, subtests,
):
    for fixture_name in COMMENT_URL_FIXTURES:
        url = request.getfixturevalue(fixture_name)
        with subtests.test(url=url):
            response = client.get(url)
            assert response.status_code == HTTPStatus.FOUND
            assert response.url.startswith(login_url)
            assert f'next={url}' in response.url


@pytest.mark.parametrize('url_fixture', COMMENT_URL_FIXTURES)
def test_comment_pages_access(
    author_client, reader_client, comment, request, url_fixture, subtests,
):
    url = request.getfixturevalue(url_fixture)

    clients_and_expected = (
        (author_client, HTTPStatus.OK),
        (reader_client, HTTPStatus.NOT_FOUND),
    )
    for client_obj, expected_status in clients_and_expected:
        with subtests.test(url=url, status=expected_status):
            response = client_obj.get(url)
            assert response.status_code == expected_status
