from django.contrib.admin import site

from cinema.models import Movie


site.register(Movie)
