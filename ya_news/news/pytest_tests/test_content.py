from http import HTTPStatus
import pytest

from news.forms import CommentForm


NEWS_ON_PAGE = 10


def test_news_count_on_home(
    client, many_news, home_url,
):
    response = client.get(home_url)
    assert response.status_code == HTTPStatus.OK
    assert 'object_list' in response.context

    news_count = response.context['object_list'].count()
    assert news_count == NEWS_ON_PAGE


def test_news_sorted_newest_first(
    client, many_news, home_url,
):
    response = client.get(home_url)
    assert 'object_list' in response.context
    news_list = response.context['object_list']

    expected_order = sorted(
        (news.date for news in many_news),
        reverse=True,
    )
    actual_order = [news.date for news in news_list]

    assert actual_order == expected_order[:len(actual_order)]


def test_comments_sorted_oldest_first(
    client, news, comments_with_dates, detail_url,
):
    response = client.get(detail_url)
    assert response.status_code == HTTPStatus.OK
    assert 'object' in response.context

    news_obj = response.context['object']
    created = [comment.created for comment in news_obj.comment_set.all()]
    assert created == sorted(created)


def test_anonymous_has_no_comment_form(
    client, news, detail_url,
):
    response = client.get(detail_url)
    assert 'form' not in response.context


def test_authorized_has_comment_form(
    author_client, news, detail_url,
):
    response = author_client.get(detail_url)
    assert 'form' in response.context
    assert isinstance(response.context['form'], CommentForm)


@pytest.mark.parametrize(
    'url_fixture',
    ('home_url', 'login_url', 'signup_url'),
)
def test_public_pages_are_available(
    client, db, request, url_fixture,
):
    url = request.getfixturevalue(url_fixture)
    response = client.get(url)

    assert response.status_code == HTTPStatus.OK


def test_news_detail_is_available(
    client, news, detail_url,
):
    response = client.get(detail_url)

    assert response.status_code == HTTPStatus.OK
