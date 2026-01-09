from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from .models import News

User = get_user_model()

class NewsAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='news_author', telegram_id=999)
        self.news = News.objects.create(
            title="Breaking News",
            content="This is a test news content.",
            author=self.user
        )

    def test_news_list(self):
        url = reverse('news-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results'] if 'results' in response.data else response.data), 1)

    def test_news_detail(self):
        url = reverse('news-detail', kwargs={'id': self.news.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "Breaking News")
