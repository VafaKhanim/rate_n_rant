from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from core.permissions import IsCuratorOrReadOnly
from core.pagination import GeneralPagination
from .models import Movie, Genre, Person, MovieCast, MovieCrew
from .serializers import *
from drf_spectacular.utils import extend_schema, extend_schema_view

# Axtarış və filtrləmə üçün bu modulları əlavə et
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend


from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(
        summary="Filmlərin siyahısı",
        description="Bütün filmlərin siyahısını əldə etmək üçün endpoint.",
        responses=MovieListSerializer(many=True),
        tags=["Movies"]
    ),
    retrieve=extend_schema(
        summary="Film detalları",
        description="Seçilmiş film haqqında tam məlumat.",
        responses=MovieDetailSerializer,
        tags=["Movies"]
    ),
    create=extend_schema(
        summary="Yeni film əlavə et",
        description="Yeni film məlumatını əlavə etmək üçün endpoint.",
        responses=MovieDetailSerializer,
        tags=["Movies"]
    ),
    update=extend_schema(
        summary="Film məlumatını yenilə",
        description="Mövcud filmin məlumatını tam yeniləmək üçün istifadə olunur.",
        responses=MovieDetailSerializer,
        tags=["Movies"]
    ),
    partial_update=extend_schema(
        summary="Film məlumatını qismən yenilə",
        description="Mövcud filmin məlumatının qismən yenilənməsi.",
        responses=MovieDetailSerializer,
        tags=["Movies"]
    ),
    destroy=extend_schema(
        summary="Filmi sil",
        description="Seçilmiş filmi silmək üçün endpoint.",
        tags=["Movies"]
    ),
)
class MovieViewSet(viewsets.ModelViewSet):
    queryset = Movie.objects.select_related().prefetch_related('genres', 'cast__person', 'crew__person').order_by('-created_at')
    pagination_class = GeneralPagination
    permission_classes = [IsCuratorOrReadOnly]
    lookup_field = 'slug'

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['type', 'release_year', 'genres']
    search_fields = ['title', 'description', 'genres__name']
    ordering_fields = ['average_rating', 'release_year', 'created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return MovieDetailSerializer
        return MovieListSerializer


@extend_schema_view(
    list=extend_schema(
        summary="Janrların siyahısı",
        description="Bütün janrların siyahısını əldə etmək üçün endpoint.",
        responses=GenreSerializer(many=True),
        tags=["Genres"]
    ),
    retrieve=extend_schema(
        summary="Janr detalları",
        description="Seçilmiş janr haqqında məlumat.",
        responses=GenreSerializer,
        tags=["Genres"]
    ),
    create=extend_schema(
        summary="Yeni janr əlavə et",
        description="Yeni janr yaratmaq üçün endpoint.",
        responses=GenreSerializer,
        tags=["Genres"]
    ),
    update=extend_schema(
        summary="Janr məlumatını yenilə",
        description="Janr məlumatının tam yenilənməsi.",
        responses=GenreSerializer,
        tags=["Genres"]
    ),
    partial_update=extend_schema(
        summary="Janr məlumatını qismən yenilə",
        description="Janr məlumatının qismən yenilənməsi.",
        responses=GenreSerializer,
        tags=["Genres"]
    ),
    destroy=extend_schema(
        summary="Janrı sil",
        description="Seçilmiş janrı silmək üçün endpoint.",
        tags=["Genres"]
    ),
)
class GenreViewSet(viewsets.ModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [IsCuratorOrReadOnly]
    lookup_field = 'slug'


@extend_schema_view(
    list=extend_schema(
        summary="Personların siyahısı",
        description="Bütün personların siyahısını əldə etmək üçün endpoint.",
        responses=PersonSerializer(many=True),
        tags=["Persons"]
    ),
    retrieve=extend_schema(
        summary="Person detalları",
        description="Seçilmiş person haqqında tam məlumat.",
        responses=PersonSerializer,
        tags=["Persons"]
    ),
    create=extend_schema(
        summary="Yeni person əlavə et",
        description="Yeni person yaratmaq üçün endpoint.",
        responses=PersonSerializer,
        tags=["Persons"]
    ),
    update=extend_schema(
        summary="Person məlumatını yenilə",
        description="Person məlumatının tam yenilənməsi.",
        responses=PersonSerializer,
        tags=["Persons"]
    ),
    partial_update=extend_schema(
        summary="Person məlumatını qismən yenilə",
        description="Person məlumatının qismən yenilənməsi.",
        responses=PersonSerializer,
        tags=["Persons"]
    ),
    destroy=extend_schema(
        summary="Personu sil",
        description="Seçilmiş personu silmək üçün endpoint.",
        tags=["Persons"]
    ),
)
class PersonViewSet(viewsets.ModelViewSet):
    queryset = Person.objects.all()
    serializer_class = PersonSerializer
    permission_classes = [IsCuratorOrReadOnly]
    lookup_field = 'slug'


@extend_schema_view(
    list=extend_schema(
        summary="Film aktyorlarının siyahısı",
        description="Filmlərə aid aktyorların siyahısını əldə etmək üçün endpoint.",
        responses=MovieCastSerializer(many=True),
        tags=["Movie Casts"]
    ),
    retrieve=extend_schema(
        summary="Film aktyoru detalları",
        description="Seçilmiş film aktyoru haqqında məlumat.",
        responses=MovieCastSerializer,
        tags=["Movie Casts"]
    ),
    create=extend_schema(
        summary="Yeni film aktyoru əlavə et",
        description="Yeni film aktyoru yaratmaq üçün endpoint.",
        responses=MovieCastSerializer,
        tags=["Movie Casts"]
    ),
    update=extend_schema(
        summary="Film aktyoru məlumatını yenilə",
        description="Film aktyoru məlumatının tam yenilənməsi.",
        responses=MovieCastSerializer,
        tags=["Movie Casts"]
    ),
    partial_update=extend_schema(
        summary="Film aktyoru məlumatını qismən yenilə",
        description="Film aktyoru məlumatının qismən yenilənməsi.",
        responses=MovieCastSerializer,
        tags=["Movie Casts"]
    ),
    destroy=extend_schema(
        summary="Film aktyorunu sil",
        description="Seçilmiş film aktyorunu silmək üçün endpoint.",
        tags=["Movie Casts"]
    ),
)
class MovieCastViewSet(viewsets.ModelViewSet):
    queryset = MovieCast.objects.all()
    serializer_class = MovieCastSerializer
    permission_classes = [IsCuratorOrReadOnly]
    lookup_field = 'pk'


@extend_schema_view(
    list=extend_schema(
        summary="Film heyətinin siyahısı",
        description="Filmlərə aid heyət üzvlərinin siyahısını əldə etmək üçün endpoint.",
        responses=MovieCrewSerializer(many=True),
        tags=["Movie Crews"]
    ),
    retrieve=extend_schema(
        summary="Heyət üzvü detalları",
        description="Seçilmiş heyət üzvü haqqında məlumat.",
        responses=MovieCrewSerializer,
        tags=["Movie Crews"]
    ),
    create=extend_schema(
        summary="Yeni heyət üzvü əlavə et",
        description="Yeni heyət üzvü yaratmaq üçün endpoint.",
        responses=MovieCrewSerializer,
        tags=["Movie Crews"]
    ),
    update=extend_schema(
        summary="Heyət üzvü məlumatını yenilə",
        description="Heyət üzvü məlumatının tam yenilənməsi.",
        responses=MovieCrewSerializer,
        tags=["Movie Crews"]
    ),
    partial_update=extend_schema(
        summary="Heyət üzvü məlumatını qismən yenilə",
        description="Heyət üzvü məlumatının qismən yenilənməsi.",
        responses=MovieCrewSerializer,
        tags=["Movie Crews"]
    ),
    destroy=extend_schema(
        summary="Heyət üzvünü sil",
        description="Seçilmiş heyət üzvünü silmək üçün endpoint.",
        tags=["Movie Crews"]
    ),
)
class MovieCrewViewSet(viewsets.ModelViewSet):
    queryset = MovieCrew.objects.all()
    serializer_class = MovieCrewSerializer
    permission_classes = [IsCuratorOrReadOnly]
    lookup_field = 'pk'
