from rest_framework import serializers
from .models import Movie, Genre, Person, MovieCast, MovieCrew

class PersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Person
        fields = ['id', 'name', 'photo', 'slug']

class MovieCastSerializer(serializers.ModelSerializer):
    person = PersonSerializer()

    class Meta:
        model = MovieCast
        fields = ['id', 'person', 'character_name']

class MovieCrewSerializer(serializers.ModelSerializer):
    person = PersonSerializer()

    class Meta:
        model = MovieCrew
        fields = ['id', 'person', 'role']

class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['id', 'name', 'slug']

class MovieListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = [
            'id', 'title', 'poster', 'release_year',
            'average_rating', 'rating_count', 'slug'
        ]

class MovieDetailSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(many=True)
    cast = MovieCastSerializer(many=True)
    crew = MovieCrewSerializer(many=True)

    class Meta:
        model = Movie
        fields = [
            'id', 'title', 'original_title', 'slug', 'type', 'description',
            'release_year', 'release_date', 'duration_minutes',
            'poster', 'trailer_url', 'language', 'country',
            'genres', 'cast', 'crew',
            'average_rating', 'rating_count', 'review_count', 'created_at'
        ]

