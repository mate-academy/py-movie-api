from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Movie
from .serializers import MovieSerializer


class MovieViewSet(APIView):
    def get(self, request):
        data = Movie.objects.all()
        serializer = MovieSerializer(data, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = MovieSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class MovieViewDetail(APIView):
    def get(self, request, pk):
        data = get_object_or_404(Movie, pk=pk)
        serializer = MovieSerializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        data = get_object_or_404(Movie, pk=pk)
        serializer = MovieSerializer(data, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        data = get_object_or_404(Movie, pk=pk)
        data.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
