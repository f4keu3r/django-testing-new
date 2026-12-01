from http import HTTPStatus

import pytest

from news.models import Comment

from . import routes


STOP_WORD = 'редиска'
ERROR_TEXT = 'Не ругайтесь!'


def test_anonymous_cannot_create_comment(
    client, news,
):
    comments_before = Comment.objects.count()
    form_data = {'text': 'Текст комментария'}

    response = client.post(
        routes.detail(news),
        data=form_data,
    )

    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(routes.login())
    assert Comment.objects.count() == comments_before


def test_author_creates_one_comment(
    author_client, author, news,
):
    comments_before = list(Comment.objects.values_list('pk', flat=True))
    form_data = {'text': 'Новый комментарий'}

    response = author_client.post(
        routes.detail(news),
        data=form_data,
    )

    assert response.status_code == HTTPStatus.FOUND
    assert Comment.objects.count() == len(comments_before) + 1

    created_comment = Comment.objects.exclude(pk__in=comments_before).get()
    assert created_comment.text == form_data['text']
    assert created_comment.author == author
    assert created_comment.news == news


def test_create_redirects_to_detail_with_anchor(
    author_client, news,
):
    comments_before = Comment.objects.count()
    detail_url = routes.detail(news)
    form_data = {'text': 'Комментарий'}

    response = author_client.post(
        routes.detail(news),
        data=form_data,
    )

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == detail_url + '#comments'
    assert Comment.objects.count() == comments_before + 1


def test_update_redirects_to_detail_with_anchor(
    author_client, comment,
):
    comments_before = Comment.objects.count()
    form_data = {'text': 'Изменённый текст'}

    response = author_client.post(
        routes.edit(comment),
        data=form_data,
    )
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == routes.detail(comment.news) + '#comments'
    assert Comment.objects.count() == comments_before


def test_delete_redirects_to_detail_with_anchor(
    author_client, comment,
):
    comments_before = Comment.objects.count()

    response = author_client.post(routes.delete(comment))

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == routes.detail(comment.news) + '#comments'
    assert Comment.objects.count() == comments_before - 1


def test_stop_word_rejected(
    author_client, news,
):
    comments_before = Comment.objects.count()
    form_data = {'text': f'Ты {STOP_WORD}!'}

    response = author_client.post(
        routes.detail(news),
        data=form_data,
    )

    assert response.status_code == HTTPStatus.OK
    assert Comment.objects.count() == comments_before

    assert 'form' in response.context
    form = response.context['form']
    assert form.errors['text'] == [ERROR_TEXT]


def test_author_updates_own_comment(
    author_client, author, news, comment,
):
    form_data = {'text': 'Изменённый текст'}

    response = author_client.post(
        routes.edit(comment),
        data=form_data,
    )
    assert response.status_code == HTTPStatus.FOUND

    updated_comment = Comment.objects.get(pk=comment.pk)
    assert updated_comment.text == form_data['text']
    assert updated_comment.author == author
    assert updated_comment.news == news


def test_author_deletes_own_comment(
    author_client, comment,
):
    pk = comment.pk
    response = author_client.post(routes.delete(comment))
    assert response.status_code == HTTPStatus.FOUND
    assert not Comment.objects.filter(pk=pk).exists()


@pytest.mark.parametrize(
    'url_builder',
    (routes.edit, routes.delete),
)
def test_reader_cannot_modify_others_comment(
    reader_client, comment, url_builder,
):
    original_text = comment.text
    original_author = comment.author
    original_news = comment.news
    form_data = {'text': 'Попытка изменения коммента'}

    response = reader_client.post(
        url_builder(comment),
        data=form_data,
    )

    assert response.status_code == HTTPStatus.NOT_FOUND

    actual_comment = Comment.objects.get(pk=comment.pk)
    assert actual_comment.text == original_text
    assert actual_comment.author == original_author
    assert actual_comment.news == original_news


def test_logout_clears_session(
    author_client,
):
    assert '_auth_user_id' in author_client.session
    response = author_client.post(routes.logout())

    assert response.status_code == HTTPStatus.OK
    assert '_auth_user_id' not in author_client.session
