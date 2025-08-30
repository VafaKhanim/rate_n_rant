from rest_framework import viewsets, permissions, status, generics # generics import edildi
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Case, When, Value, IntegerField, Q, F
from django.shortcuts import get_object_or_404 # get_object_or_404 import edildi
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter

from accounts.models import CustomUser # CustomUser modelini import edin
from titles.models import Movie
from .models import Review
from .serializers import ReviewSerializer, ReviewCreateUpdateSerializer
from core.permissions import IsOwnerOrModerator, IsModerator
from .filters import ReviewFilter
from core.pagination import ReviewPagination



# --- Rate Limiting üçün ---
class ReviewAnonThrottle(AnonRateThrottle):
    scope = 'review_anon'  # settings.py-da təyin olunmalıdır


class ReviewUserThrottle(UserRateThrottle):
    scope = 'review_user'  # settings.py-da təyin olunmalıdır


@extend_schema(tags=["Reviews"])
class ReviewViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrModerator]
    pagination_class = ReviewPagination

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ReviewFilter
    search_fields = ['review_text', 'user__username']
    ordering_fields = ['created_at', 'rating', 'like_count']
    throttle_classes = [ReviewAnonThrottle, ReviewUserThrottle]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ReviewCreateUpdateSerializer
        return ReviewSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Review.objects.none()

        queryset = Review.objects.all()
        if not (self.request.user.is_authenticated and self.request.user.role in ['moderator', 'admin']):
            queryset = queryset.filter(is_hidden=False)

        movie_id = self.request.query_params.get('movie')
        if movie_id:
            queryset = queryset.filter(movie_id=movie_id)
        else:
            return queryset.none()

        if not (self.request.user.is_authenticated and self.request.user.role in ['moderator', 'admin']):
            if self.request.user.is_authenticated:
                queryset = queryset.filter(
                    Q(review_text__isnull=False, review_text__gt='') |
                    Q(user=self.request.user)
                )
            else:
                queryset = queryset.filter(review_text__isnull=False, review_text__gt='')

        queryset = queryset.annotate(
            like_count=Count('likes'),
            is_verified=Case(
                When(user__is_verified=True, then=Value(1)),
                default=Value(0),
                output_field=IntegerField()
            )
        ).order_by('-is_verified', '-like_count', '-created_at')
        return queryset

    @extend_schema(
        summary="Rəylərin siyahısı",
        description="Filmə görə süzülmüş rəylərin siyahısını verir. `movie` query parametri mütləqdir.",
        responses={200: ReviewSerializer(many=True)},
        parameters=[
            OpenApiParameter(
                name="movie",
                type=str,
                location=OpenApiParameter.QUERY,
                description="Film ID-sinə görə filterləmə.",
                required=True,
            )
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        summary="Rəyi görüntülə",
        description="Verilən ID-yə əsasən bir rəyi detallı olaraq göstərir.",
        responses={200: ReviewSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(
        summary="Yeni rəy əlavə et",
        description="Yeni bir rəy yaradır. Yalnız qeydiyyatdan keçmiş istifadəçilər üçün icazəlidir.",
        request=ReviewCreateUpdateSerializer,
        responses={201: ReviewSerializer}
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(
        summary="Rəyi tam yenilə",
        description="Rəy sahibi və ya moderator tərəfindən tam yenilənə bilər.",
        request=ReviewCreateUpdateSerializer,
        responses={200: ReviewSerializer}
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(
        summary="Rəyi qismən yenilə",
        description="Rəy sahibinə və ya moderatora qismən dəyişiklik icazəsi verir.",
        request=ReviewCreateUpdateSerializer,
        responses={200: ReviewSerializer}
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(
        summary="Rəyi sil",
        description="Rəy sahibi və ya moderator tərəfindən silinə bilər.",
        responses={204: OpenApiResponse(description="Deleted successfully")}
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @extend_schema(
        summary="Rəyə like/unlike et",
        description="Əgər istifadəçi artıq like edibsə, onu geri götürür; əks halda like əlavə edir.",
        methods=['POST'],
        responses={200: OpenApiResponse(description="Like toggled")}
    )
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def toggle_like(self, request, pk=None):
        review = self.get_object()
        user = request.user

        if user in review.likes.all():
            review.likes.remove(user)
            status_message = 'unliked'
        else:
            review.likes.add(user)
            status_message = 'liked'

        review.refresh_from_db()
        return Response({
            'status': status_message,
            'likes_count': review.likes.count(),
            'has_liked': (user in review.likes.all())
        }, status=status.HTTP_200_OK)



@extend_schema(tags=["Moderator Reviews"])
class ModeratorReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsModerator]
    pagination_class = ReviewPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ReviewFilter
    search_fields = ['review_text', 'user__username', 'movie__title']
    ordering_fields = ['created_at', 'rating', 'like_count']

    @extend_schema(
        summary="Rəyi sil",
        description="Moderator tərəfindən rəy tamamilə silinir.",
        responses={204: OpenApiResponse(description="Review deleted successfully")}
    )
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(
        summary="Rəyi yenilə (yalnız müəyyən sahələr)",
        description="Yalnız `is_spoiler` və `is_hidden` sahələrini dəyişmək üçün istifadə olunur.",
        request=ReviewSerializer,
        responses={200: ReviewSerializer}
    )
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        if 'is_spoiler' in serializer.validated_data:
            instance.is_spoiler = serializer.validated_data['is_spoiler']
        if 'is_hidden' in serializer.validated_data:
            instance.is_hidden = serializer.validated_data['is_hidden']

        instance.save()
        return Response(self.get_serializer(instance).data)

    @extend_schema(
        summary="Rəyi qismən yenilə",
        description="Update metodu ilə eynidir, `is_spoiler` və `is_hidden` sahələrini dəyişmək üçün istifadə olunur.",
        request=ReviewSerializer,
        responses={200: ReviewSerializer}
    )
    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)




@extend_schema(tags=["Reviews"])
class UserReviewsListAPIView(generics.ListAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = ReviewPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['review_text', 'movie__title']
    ordering_fields = ['created_at', 'rating', 'like_count']

    @extend_schema(
        summary="İstifadəçinin rəyləri",
        description="Verilmiş `username`-ə sahib istifadəçinin rəylərini siyahı şəklində göstərir.",
        parameters=[
            OpenApiParameter(
                name='username',
                description='İstifadəçi adı əsasında filterləmə',
                required=True,
                type=str,
                location=OpenApiParameter.PATH
            )
        ],
        responses=ReviewSerializer(many=True)
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        username = self.kwargs.get('username')
        user = get_object_or_404(CustomUser, username=username)
        queryset = Review.objects.filter(user=user)
        queryset = queryset.annotate(
            like_count=Count('likes'),
            is_verified=Case(
                When(user__is_verified=True, then=Value(1)),
                default=Value(0),
                output_field=IntegerField()
            )
        ).order_by('-is_verified', '-like_count', '-created_at')
        return queryset




