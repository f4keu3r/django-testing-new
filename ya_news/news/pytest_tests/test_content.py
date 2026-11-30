from http import HTTPStatus

from django.urls import reverse

from news.forms import CommentForm


NEWS_ON_PAGE = 10


def test_news_count_on_home(
        client, many_news,
):
    response = client.get(reverse('news:home'))
    assert response.status_code == HTTPStatus.OK

    news_count = len(response.context['object_list'])
    assert news_count == NEWS_ON_PAGE


def test_news_sorted_newest_first(
        client, many_news,
):
    response = client.get(reverse('news:home'))
    news_list = response.context['object_list']

    expected_order = sorted(
        [item.date for item in many_news],
        reverse=True,
    )
    actual_order = [item.date for item in news_list]

    assert actual_order == expected_order[:len(actual_order)]


def test_comments_sorted_oldest_first(
        client, news, comments_with_dates, urls_for_tests
):
    response = client.get(urls_for_tests['detail'])
    assert response.status_code == HTTPStatus.OK

    news_obj = response.context['object']

    created = [c.created for c in news_obj.comment_set.all()]
    assert created == sorted(created)


def test_anonymous_has_no_comment_form(
        client, news, urls_for_tests
):
    response = client.get(urls_for_tests['detail'])
    assert 'form' not in response.context


def test_authorized_has_comment_form(
        author_client, news, urls_for_tests
):
    response = author_client.get(urls_for_tests['detail'])
    assert isinstance(response.context['form'], CommentForm)
