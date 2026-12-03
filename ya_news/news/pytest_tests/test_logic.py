from http import HTTPStatus

import pytest

from news.models import Comment


STOP_WORD = 'редиска'
ERROR_TEXT = 'Не ругайтесь!'


def test_anonymous_cannot_create_comment(
    client, news, detail_url, login_url,
):
    comments_before = Comment.objects.count()
    form_data = {'text': 'Текст комментария'}

    response = client.post(
        detail_url,
        data=form_data,
    )

    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(login_url)
    assert Comment.objects.count() == comments_before


def test_author_creates_one_comment(
    author_client, author, news, detail_url,
):
    comments_before = list(Comment.objects.values_list('pk', flat=True))
    form_data = {'text': 'Новый комментарий'}

    response = author_client.post(
        detail_url,
        data=form_data,
    )

    assert response.status_code == HTTPStatus.FOUND
    assert Comment.objects.count() == len(comments_before) + 1

    created_comment = Comment.objects.exclude(pk__in=comments_before).get()
    assert created_comment.text == form_data['text']
    assert created_comment.author == author
    assert created_comment.news == news


def test_create_redirects_to_detail_with_anchor(
    author_client, news, detail_url,
):
    comments_before = Comment.objects.count()
    form_data = {'text': 'Комментарий'}

    response = author_client.post(
        detail_url,
        data=form_data,
    )

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == f'{detail_url}#comments'
    assert Comment.objects.count() == comments_before + 1


def test_update_redirects_to_detail_with_anchor(
    author_client, comment, edit_url, detail_url,
):
    comments_before = Comment.objects.count()
    form_data = {'text': 'Изменённый текст'}

    response = author_client.post(
        edit_url,
        data=form_data,
    )
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == f'{detail_url}#comments'
    assert Comment.objects.count() == comments_before


def test_delete_redirects_to_detail_with_anchor(
    author_client, comment, delete_url, detail_url,
):
    comments_before = Comment.objects.count()

    response = author_client.post(delete_url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == f'{detail_url}#comments'
    assert Comment.objects.count() == comments_before - 1


def test_stop_word_rejected(
    author_client, news, detail_url,
):
    comments_before = Comment.objects.count()
    form_data = {'text': f'Ты {STOP_WORD}!'}

    response = author_client.post(
        detail_url,
        data=form_data,
    )

    assert response.status_code == HTTPStatus.OK
    assert Comment.objects.count() == comments_before

    assert 'form' in response.context
    form = response.context['form']
    assert form.errors['text'] == [ERROR_TEXT]


def test_author_updates_own_comment(
    author_client, author, news, comment, edit_url,
):
    comments_before = Comment.objects.count()
    form_data = {'text': 'Изменённый текст'}

    response = author_client.post(
        edit_url,
        data=form_data,
    )
    assert response.status_code == HTTPStatus.FOUND
    assert Comment.objects.count() == comments_before

    updated_comment = Comment.objects.get(pk=comment.pk)
    assert updated_comment.text == form_data['text']
    assert updated_comment.author == author
    assert updated_comment.news == news


def test_author_deletes_own_comment(
    author_client, comment, delete_url,
):
    comments_before = Comment.objects.count()
    pk = comment.pk
    response = author_client.post(delete_url)
    assert response.status_code == HTTPStatus.FOUND
    assert not Comment.objects.filter(pk=pk).exists()
    assert Comment.objects.count() == comments_before - 1


@pytest.mark.parametrize(
    'url_fixture',
    ('edit_url', 'delete_url'),
)
def test_reader_cannot_modify_others_comment(
    reader_client, comment, request, url_fixture,
):
    comments_before = Comment.objects.count()
    url = request.getfixturevalue(url_fixture)
    original_text = comment.text
    original_author = comment.author
    original_news = comment.news
    form_data = {'text': 'Попытка изменения коммента'}

    response = reader_client.post(
        url,
        data=form_data,
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert Comment.objects.count() == comments_before

    actual_comment = Comment.objects.get(pk=comment.pk)
    assert actual_comment.text == original_text
    assert actual_comment.author == original_author
    assert actual_comment.news == original_news


def test_logout_clears_session(
    author_client, logout_url,
):
    assert '_auth_user_id' in author_client.session
    response = author_client.post(logout_url)

    assert response.status_code == HTTPStatus.OK
    assert '_auth_user_id' not in author_client.session
