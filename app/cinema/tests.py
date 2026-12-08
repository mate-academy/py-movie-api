from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from app.cinema.models import Movie


class MovieAPITests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.movie = Movie.objects.create(
            title="Matrix",
            description="Sci-fi",
            duration=136,
        )

    def test_get_movie_list(self) -> None:
        url = reverse("movie-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_movie(self) -> None:
        url = reverse("movie-list")
        payload = {
            "title": "Inception",
            "description": "Dreams",
            "duration": 148,
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

    def test_get_movie_detail(self) -> None:
        url = reverse("movie-detail", args=[self.movie.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_movie(self) -> None:
        url = reverse("movie-detail", args=[self.movie.pk])
        payload = {
            "title": "Matrix Reloaded",
            "description": "Sequel",
            "duration": 138,
        }
        response = self.client.put(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_movie(self) -> None:
        url = reverse("movie-detail", args=[self.movie.pk])
        response = self.client.delete(url)
        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )
