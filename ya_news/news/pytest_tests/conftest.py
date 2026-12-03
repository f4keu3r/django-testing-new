from datetime import date, timedelta

import pytest
from django.urls import reverse
from django.test import Client
from django.utils import timezone

from news.models import News, Comment


NEWS_ON_PAGE = 10
NEWS_TITLE = 'test-news'
NEWS_TEXT = 'test-text'
COMMENT_TEXT = 'test-comment'


@pytest.fixture
def home_url():
    return reverse('news:home')


@pytest.fixture
def login_url():
    return reverse('users:login')


@pytest.fixture
def logout_url():
    return reverse('users:logout')


@pytest.fixture
def signup_url():
    return reverse('users:signup')


@pytest.fixture
def detail_url(news):
    return reverse('news:detail', args=(news.pk,))


@pytest.fixture
def edit_url(comment):
    return reverse('news:edit', args=(comment.pk,))


@pytest.fixture
def delete_url(comment):
    return reverse('news:delete', args=(comment.pk,))


@pytest.fixture
def author(django_user_model, db):
    return django_user_model.objects.create(username='Автор')


@pytest.fixture
def reader(django_user_model, db):
    return django_user_model.objects.create(username='Читатель')


@pytest.fixture
def author_client(author):
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def reader_client(reader):
    client = Client()
    client.force_login(reader)
    return client


@pytest.fixture
def news(db):
    return News.objects.create(
        title=NEWS_TITLE,
        text=NEWS_TEXT,
    )


@pytest.fixture
def many_news(db):
    today = date.today()
    return News.objects.bulk_create(
        News(
            title=f'{NEWS_TITLE} {index}',
            text=NEWS_TEXT,
            date=today - timedelta(days=index),
        )
        for index in range(NEWS_ON_PAGE + 1)
    )


@pytest.fixture
def comment(author, news, db):
    return Comment.objects.create(
        news=news,
        author=author,
        text=COMMENT_TEXT,
    )


@pytest.fixture
def comments_with_dates(author, news, db):
    comments = []
    for index in range(3):
        comment = Comment.objects.create(
            news=news,
            author=author,
            text=f'Комментарий {index}',
        )
        Comment.objects.filter(pk=comment.pk).update(
            created=timezone.now() - timedelta(days=index)
        )
        comment.refresh_from_db()
        comments.append(comment)
    return comments
