from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q

from titles.models import Movie, Person
from accounts.models import CustomUser

from titles.serializers import MovieListSerializer, PersonSerializer
from accounts.serializers.user import UserSerializer

from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse


class SearchAPIView(APIView):
    """
    Platformada ümumi axtarış üçün API endpointi.
    - Filmlər (title, original_title, janrlar)
    - İnsanlar (name)
    - İstifadəçilər (username)
    """

    @extend_schema(
        summary="Platformada ümumi axtarış",
        description=(
            "Bu endpoint filmlər, insanlər və istifadəçilər üzrə axtarış aparır. "
            "Axtarış sorğusu 'q' query parametri ilə verilməlidir və ən azı 2 simvol olmalıdır. "
            "Nəticələr hər kateqoriya üçün maksimum 10 ədəd olacaq şəkildə qaytarılır."
        ),
        parameters=[
            OpenApiParameter(
                name="q",
                description="Axtarış sorğusu mətni (minimum 2 simvol).",
                required=True,
                type=str,
                location=OpenApiParameter.QUERY
            )
        ],
        responses={
            200: OpenApiResponse(
                description="Axtarış nəticələri (movies, people, users) JSON formatında.",
                response=None,
            ),
            400: OpenApiResponse(
                description="Axtarış sorğusu çox qısadır və ya boşdur.",
                response=None,
            ),
        },
        tags=["Search"],
    )
    def get(self, request, *args, **kwargs):
        query = request.query_params.get('q', '').strip()

        if not query or len(query) < 2:
            return Response(
                {"detail": "Axtarış sorğusu minimum 2 simvol olmalıdır."},
                status=status.HTTP_400_BAD_REQUEST
            )

        movies_query = Q(title__icontains=query) | Q(original_title__icontains=query) | Q(genres__name__icontains=query)
        people_query = Q(name__icontains=query)
        users_query = Q(username__icontains=query)

        movies = Movie.objects.filter(movies_query).distinct().prefetch_related('genres')[:10]
        people = Person.objects.filter(people_query).distinct()[:10]
        users = CustomUser.objects.filter(users_query).distinct()[:10]

        movies_serializer = MovieListSerializer(movies, many=True)
        people_serializer = PersonSerializer(people, many=True)
        users_serializer = UserSerializer(users, many=True)

        return Response({
            "movies": movies_serializer.data,
            "people": people_serializer.data,
            "users": users_serializer.data,
        }, status=status.HTTP_200_OK)
