from rest_framework import serializers
from .models import Watchlist
from titles.serializers import MovieDetailSerializer  # Film məlumatlarını daxil etmək üçün


class WatchlistSerializer(serializers.ModelSerializer):
    """
    Watchlist modelini JSON formatına çevirmək üçün serializator.
    """
    movies = MovieDetailSerializer(many=True, read_only=True)
    movie_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text="İzləmə siyahısına əlavə ediləcək film ID-ləri."
    )

    class Meta:
        model = Watchlist
        fields = ['id', 'user', 'movies', 'movie_ids']
        read_only_fields = ['user']

    def create(self, validated_data):
        user = self.context['request'].user
        if Watchlist.objects.filter(user=user).exists():
            raise serializers.ValidationError("Bu istifadəçi artıq bir izləmə siyahısına malikdir.")

        movie_ids = validated_data.pop('movie_ids', [])
        watchlist = Watchlist.objects.create(user=user, **validated_data)
        watchlist.movies.set(movie_ids)
        return watchlist

    def update(self, instance, validated_data):
        # 'movie_ids' sahəsi `update` əməliyyatını xüsusi idarə etmək üçün
        movie_ids = validated_data.pop('movie_ids', None)
        if movie_ids is not None:
            instance.movies.set(movie_ids)

        # Digər sahələri yeniləyin
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance
