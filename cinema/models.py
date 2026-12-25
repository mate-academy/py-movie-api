from django.contrib.auth.models import AbstractUser
from django.db import models



class Movie(models.Model):
    title = models.TextField()
    description = models.TextField()
    duration = models.IntegerField()

    def __str__(self):
        return f"Movie {self.title} duration is {self.duration}"



class User(AbstractUser):
    pass
