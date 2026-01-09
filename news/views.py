from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import News
from .serializers import NewsSerializer

class NewsListView(generics.ListAPIView):
    """GET /api/v1/news/"""
    queryset = News.objects.filter(is_published=True)
    serializer_class = NewsSerializer
    permission_classes = [AllowAny]

class NewsDetailView(generics.RetrieveAPIView):
    """GET /api/v1/news/{id}/"""
    queryset = News.objects.filter(is_published=True)
    serializer_class = NewsSerializer
    permission_classes = [AllowAny]
    lookup_field = 'id'
