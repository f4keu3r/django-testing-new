from django.urls import reverse


def home():
    return reverse('news:home')


def detail(news):
    return reverse('news:detail', args=[news.pk])


def edit(comment):
    return reverse('news:edit', args=[comment.pk])


def delete(comment):
    return reverse('news:delete', args=[comment.pk])


def login():
    return reverse('users:login')


def logout():
    return reverse('users:logout')


def signup():
    return reverse('users:signup')
