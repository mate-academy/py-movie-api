from rest_framework import status
from rest_framework.test import APITestCase

from cinema.models import Movie

MOVIES_URL = "/api/cinema/movies/"


class MovieApiTests(APITestCase):
    fixtures = ["cinema_service_db_data.json"]

    def setUp(self) -> None:
        self.payload = {
            "title": "Heat",
            "description": "A crew of thieves is hunted by a detective.",
            "duration": 170,
        }

    def test_list_movies(self) -> None:
        response = self.client.get(MOVIES_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

    def test_retrieve_movie(self) -> None:
        response = self.client.get(f"{MOVIES_URL}2/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Inception")
        self.assertEqual(
            set(response.data), {"id", "title", "description", "duration"}
        )

    def test_create_movie(self) -> None:
        response = self.client.post(MOVIES_URL, self.payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        movie = Movie.objects.get(pk=response.data["id"])
        for field, value in self.payload.items():
            self.assertEqual(getattr(movie, field), value)

    def test_create_invalid_movie(self) -> None:
        response = self.client.post(MOVIES_URL, {"title": "Heat"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(set(response.data), {"description", "duration"})

    def test_update_movie(self) -> None:
        response = self.client.put(f"{MOVIES_URL}1/", self.payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Movie.objects.get(pk=1).title, "Heat")

    def test_update_invalid_movie(self) -> None:
        response = self.client.put(f"{MOVIES_URL}1/", {"title": "Heat"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_movie(self) -> None:
        response = self.client.delete(f"{MOVIES_URL}1/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Movie.objects.filter(pk=1).exists())

    def test_missing_movie_returns_404(self) -> None:
        url = f"{MOVIES_URL}999/"
        for response in (
            self.client.get(url),
            self.client.put(url, self.payload),
            self.client.delete(url),
        ):
            self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
