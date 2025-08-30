from rest_framework import serializers
from titles.serializers import MovieListSerializer, PersonSerializer
from accounts.serializers.user import UserSerializer

# Axtarış nəticələrini qruplaşdırmaq üçün ümumi bir seriyalaşdırıcı
class SearchResultsSerializer(serializers.Serializer):
    """
    Filmlər, insanlar və istifadəçilər üçün axtarış nəticələrini birləşdirir.
    """
    movies = MovieListSerializer(many=True)
    people = PersonSerializer(many=True)
    users = UserSerializer(many=True)
