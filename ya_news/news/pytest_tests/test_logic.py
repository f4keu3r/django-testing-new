from http import HTTPStatus

import pytest

from news.models import Comment


STOP_WORD = 'редиска'
ERROR_TEXT = 'Не ругайтесь!'
NEW_TEXT = 'Изменённый текст'


def test_anonymous_cannot_create_comment(
        client, news, urls_for_tests
):
    comments_before = Comment.objects.count()

    response = client.post(
        urls_for_tests['detail'],
        data={'text': 'Текст комментария'},
    )

    assert response.status_code == HTTPStatus.FOUND
    assert urls_for_tests['login'] in response.url
    assert Comment.objects.count() == comments_before


def test_author_creates_one_comment(
        author_client, author, news, urls_for_tests
):
    comments_before = Comment.objects.count()
    text = 'Новый комментарий'

    response = author_client.post(
        urls_for_tests['detail'],
        data={'text': text},
    )

    assert response.status_code == HTTPStatus.FOUND
    assert Comment.objects.count() == comments_before + 1

    created_comment = Comment.objects.latest('pk')
    assert created_comment.text == text
    assert created_comment.author == author
    assert created_comment.news == news


def test_create_redirects_to_detail_with_anchor(
        author_client, news, urls_for_tests,
):
    response = author_client.post(
        urls_for_tests['detail'],
        data={'text': 'Комментарий'},
    )
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == urls_for_tests['detail'] + '#comments'


def test_update_redirects_to_detail_with_anchor(
        author_client, comment, urls_for_tests
):
    response = author_client.post(
        urls_for_tests['edit'],
        data={'text': NEW_TEXT},
    )
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == urls_for_tests['detail'] + '#comments'


def test_delete_redirects_to_detail_with_anchor(
        author_client, comment, urls_for_tests,
):
    response = author_client.post(urls_for_tests['delete'])

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == urls_for_tests['detail'] + '#comments'


def test_stop_word_rejected(
        author_client, news, urls_for_tests,
):
    comments_before = Comment.objects.count()

    response = author_client.post(
        urls_for_tests['detail'],
        data={'text': f'Ты {STOP_WORD}!'},
    )

    assert response.status_code == HTTPStatus.OK
    assert Comment.objects.count() == comments_before

    form = response.context['form']
    assert form.errors['text'] == [ERROR_TEXT]


def test_author_updates_own_comment(
        author_client, author, news, comment, urls_for_tests
):
    new_text = NEW_TEXT

    response = author_client.post(
        urls_for_tests['edit'],
        data={'text': new_text},
    )
    assert response.status_code == HTTPStatus.FOUND

    comment.refresh_from_db()
    assert comment.text == new_text
    assert comment.author == author
    assert comment.news == news


def test_author_deletes_own_comment(
        author_client, comment, urls_for_tests
):
    pk = comment.pk
    response = author_client.post(urls_for_tests['delete'])
    assert response.status_code == HTTPStatus.FOUND
    assert not Comment.objects.filter(pk=pk).exists()


@pytest.mark.parametrize('url_name', ['edit', 'delete'])
def test_reader_cannot_modify_others_comment(
    reader_client, author, news, comment, urls_for_tests, url_name
):
    original_text = comment.text

    response = reader_client.post(
        urls_for_tests[url_name],
        data={'text': 'Попытка изменения коммента'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    comment.refresh_from_db()
    assert comment.text == original_text
    assert comment.author == author
    assert comment.news == news
