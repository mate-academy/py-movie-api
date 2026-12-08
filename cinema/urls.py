from django.urls import path

from .views import MovieViewSet, MovieViewDetail

urlpatterns = [
    path("", MovieViewSet.as_view()),
    path("<int:pk>/", MovieViewDetail.as_view()),
]

app_name = "cinema"
