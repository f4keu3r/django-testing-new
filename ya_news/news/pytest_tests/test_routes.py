from http import HTTPStatus

from . import routes


def test_anonymous_redirected_to_login(client, comment, subtests):
    edit_url = routes.edit(comment)
    delete_url = routes.delete(comment)
    login_url = routes.login()

    for url in (edit_url, delete_url):
        with subtests.test(url=url):
            response = client.get(url)

            assert response.status_code == HTTPStatus.FOUND
            assert response.url.startswith(login_url)
            assert f'next={url}' in response.url


def test_comment_pages_access(author_client, reader_client, comment, subtests):
    edit_url = routes.edit(comment)
    delete_url = routes.delete(comment)

    clients_and_expected = (
        (author_client, HTTPStatus.OK),
        (reader_client, HTTPStatus.NOT_FOUND),
    )

    for url in (edit_url, delete_url):
        for client_obj, expected_status in clients_and_expected:
            with subtests.test(url=url, status=expected_status):
                response = client_obj.get(url)
                assert response.status_code == expected_status
