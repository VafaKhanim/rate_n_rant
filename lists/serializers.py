# lists/serializers.py

from rest_framework import serializers
from .models import List, ListLike
# titles.serializers-dən düzgün serializatoru import edirik
from titles.serializers import MovieDetailSerializer


class ListSerializer(serializers.ModelSerializer):
    """
    List modelini JSON formatına çevirmək üçün serializator.
    """
    # movies sahəsini MovieDetailSerializer ilə yeniləyirik
    movies = MovieDetailSerializer(many=True, read_only=True)
    movie_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text="Siyahıya əlavə ediləcək film ID-ləri."
    )
    like_count = serializers.IntegerField(read_only=True)
    has_liked = serializers.SerializerMethodField()
    is_curator_list = serializers.BooleanField(read_only=True)

    class Meta:
        model = List
        fields = [
            'id', 'name', 'description', 'user', 'movies', 'movie_ids',
            'is_private', 'like_count', 'has_liked', 'is_curator_list'
        ]
        read_only_fields = ['user']

    def get_has_liked(self, obj):
        user = self.context['request'].user
        if user.is_authenticated:
            return ListLike.objects.filter(user=user, list=obj).exists()
        return False

    def create(self, validated_data):
        user = self.context['request'].user
        movie_ids = validated_data.pop('movie_ids', [])

        if user.is_authenticated and user.role == 'curator':
            validated_data['is_curator_list'] = True

        instance = List.objects.create(user=user, **validated_data)
        instance.movies.set(movie_ids)
        return instance

    def update(self, instance, validated_data):
        user = self.context['request'].user
        movie_ids = validated_data.pop('movie_ids', None)

        if movie_ids is not None:
            instance.movies.set(movie_ids)

        if instance.is_curator_list and user.role != 'curator':
            raise serializers.ValidationError("Kürator siyahılarını yalnız küratorlar redaktə edə bilər.")

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance
