from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from cinema.models import Movie
from cinema.serializers import MovieSerializer

MOVIE_LIST_URL = reverse("cinema:movie-list")


def get_detail_url(movie_id: int) -> str:
    return reverse("cinema:movie-detail", args=[movie_id])


class MovieApiTests(APITestCase):
    def setUp(self) -> None:
        self.movie = Movie.objects.create(
            title="Heat",
            description="A detective hunts a crew of robbers.",
            duration=170,
        )
        self.payload = {
            "title": "Alien",
            "description": "A crew meets a deadly creature.",
            "duration": 117,
        }

    def test_urls_match_the_task(self) -> None:
        self.assertEqual(MOVIE_LIST_URL, "/api/cinema/movies/")
        self.assertEqual(get_detail_url(1), "/api/cinema/movies/1/")

    def test_list_returns_all_movies(self) -> None:
        Movie.objects.create(**self.payload)

        response = self.client.get(MOVIE_LIST_URL)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        movies = MovieSerializer(Movie.objects.all(), many=True)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data, movies.data)

    def test_retrieve_returns_movie(self) -> None:
        response = self.client.get(get_detail_url(self.movie.id))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                "id": self.movie.id,
                "title": "Heat",
                "description": "A detective hunts a crew of robbers.",
                "duration": 170,
            },
        )

    def test_create_saves_movie(self) -> None:
        response = self.client.post(
            MOVIE_LIST_URL, self.payload, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        movie = Movie.objects.get(pk=response.data["id"])
        for field, value in self.payload.items():
            with self.subTest(field=field):
                self.assertEqual(getattr(movie, field), value)

    def test_update_changes_only_given_movie(self) -> None:
        other_movie = Movie.objects.create(
            title="Up", description="A house flies away.", duration=96
        )

        response = self.client.put(
            get_detail_url(self.movie.id), self.payload, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data, {"id": self.movie.id, **self.payload}
        )
        self.movie.refresh_from_db()
        other_movie.refresh_from_db()
        self.assertEqual(self.movie.title, "Alien")
        self.assertEqual(other_movie.title, "Up")

    def test_delete_removes_only_given_movie(self) -> None:
        other_movie = Movie.objects.create(**self.payload)

        response = self.client.delete(get_detail_url(self.movie.id))

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(list(Movie.objects.all()), [other_movie])

    def test_create_and_update_require_all_fields(self) -> None:
        for field in self.payload:
            payload = {**self.payload}
            payload.pop(field)
            with self.subTest(field=field):
                created = self.client.post(
                    MOVIE_LIST_URL, payload, format="json"
                )
                updated = self.client.put(
                    get_detail_url(self.movie.id), payload, format="json"
                )
                for response in (created, updated):
                    self.assertEqual(
                        response.status_code, status.HTTP_400_BAD_REQUEST
                    )
                    self.assertEqual(list(response.data), [field])

        self.assertEqual(Movie.objects.count(), 1)
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.title, "Heat")

    def test_create_rejects_wrong_values(self) -> None:
        wrong_values = (
            ("title", ""),
            ("title", "a" * 256),
            ("duration", -1),
            ("duration", "long"),
        )
        for field, value in wrong_values:
            with self.subTest(field=field, value=value):
                response = self.client.post(
                    MOVIE_LIST_URL,
                    {**self.payload, field: value},
                    format="json",
                )
                self.assertEqual(
                    response.status_code, status.HTTP_400_BAD_REQUEST
                )
                self.assertEqual(list(response.data), [field])

    def test_missing_movie_returns_404(self) -> None:
        url = get_detail_url(self.movie.id + 1)
        responses = {
            "GET": self.client.get(url),
            "PUT": self.client.put(url, self.payload, format="json"),
            "DELETE": self.client.delete(url),
        }
        for method, response in responses.items():
            with self.subTest(method=method):
                self.assertEqual(
                    response.status_code, status.HTTP_404_NOT_FOUND
                )

    def test_other_methods_are_not_allowed(self) -> None:
        detail_url = get_detail_url(self.movie.id)
        responses = {
            "PUT list": self.client.put(MOVIE_LIST_URL),
            "DELETE list": self.client.delete(MOVIE_LIST_URL),
            "POST detail": self.client.post(detail_url),
            "PATCH detail": self.client.patch(detail_url),
        }
        for name, response in responses.items():
            with self.subTest(request=name):
                self.assertEqual(
                    response.status_code,
                    status.HTTP_405_METHOD_NOT_ALLOWED,
                )
