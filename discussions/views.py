from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Count, Sum, Case, When, IntegerField
from django.shortcuts import get_object_or_404
from .models import Discussion, Vote, Report
from accounts.models import CustomUser
from .serializers import DiscussionSerializer, VoteSerializer, ReportSerializer
from core.permissions import IsOwnerOrModerator, IsModerator, IsOwner
from .filters import DiscussionFilter
from core.pagination import ReviewPagination # ReviewPagination sinfi import edildi
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse



# --- Rate Limiting üçün ---
class DiscussionAnonThrottle(AnonRateThrottle):
    scope = 'discussion_anon'

class DiscussionUserThrottle(UserRateThrottle):
    scope = 'discussion_user'


@extend_schema(
    tags=["Discussions"],
    summary="Filtrasiya ilə müzakirə siyahısı və yeni müzakirə yaratmaq",
    description="Bu endpoint vasitəsilə istifadəçilər müəyyən bir filmə aid müzakirələri görə və autentifikasiya olunmuş istifadəçilər yeni müzakirə yarada bilərlər.",
    parameters=[
        OpenApiParameter(name="movie", description="Müzakirələrin aid olduğu film ID-si", required=False, type=int),
        OpenApiParameter(name="search", description="Başlıq, məzmun və ya istifadəçi adına görə axtarış", required=False, type=str),
        OpenApiParameter(name="ordering", description="Sıralama üçün: created_at, upvotes, downvotes, total_votes", required=False, type=str),
    ],
    responses={
        200: DiscussionSerializer(many=True),
        201: DiscussionSerializer,
        400: OpenApiResponse(description="Yaratmaq üçün 'movie' parametri tələb olunur")
    }
)
class DiscussionListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = DiscussionSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = ReviewPagination

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = DiscussionFilter
    search_fields = ['title', 'content', 'user__username']
    ordering_fields = ['created_at', 'upvotes', 'downvotes', 'total_votes']

    throttle_classes = [DiscussionAnonThrottle, DiscussionUserThrottle]

    def get_queryset(self):
        queryset = Discussion.objects.annotate(
            upvotes=Count(Case(When(votes__vote_type=1, then=1), output_field=IntegerField())),
            downvotes=Count(Case(When(votes__vote_type=-1, then=1), output_field=IntegerField())),
            total_votes=Sum('votes__vote_type', default=0, output_field=IntegerField())
        )
        movie_id = self.request.query_params.get('movie')
        if not movie_id:
            return queryset.none()
        return queryset.filter(movie_id=movie_id, parent=None).order_by('-created_at')

    def perform_create(self, serializer):
        movie_id = self.request.query_params.get('movie')
        if not movie_id:
            raise ValidationError("Müzakirə yaratmaq üçün 'movie' parametri tələb olunur.")
        parent = serializer.validated_data.get('parent')
        if parent:
            if parent.locked:
                raise PermissionDenied("Bu müzakirə kilidlidir. Cavab əlavə etmək mümkün deyil.")
            serializer.save(user=self.request.user, movie=parent.movie)
        else:
            serializer.save(user=self.request.user, movie_id=movie_id)


@extend_schema(
    tags=["Discussions"],
    summary="Müzakirə detalları, yeniləmə və silinmə",
    description="Verilmiş müzakirəni görüntülə, redaktə et və ya sil. Yalnız sahiblər və moderatorlar bu əməliyyatları yerinə yetirə bilər.",
    responses={
        200: DiscussionSerializer,
        403: OpenApiResponse(description="İcazəniz yoxdur"),
        404: OpenApiResponse(description="Müzakirə tapılmadı")
    }
)
class DiscussionRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Discussion.objects.all()
    serializer_class = DiscussionSerializer
    permission_classes = [IsOwnerOrModerator]
    throttle_classes = [DiscussionUserThrottle]

    def perform_update(self, serializer):
        instance = self.get_object()
        user = self.request.user
        if hasattr(user, 'is_moderator') and user.is_moderator:
            if 'locked' in serializer.validated_data and serializer.validated_data['locked'] != instance.locked:
                instance.locked = serializer.validated_data['locked']
            if 'violent' in serializer.validated_data and serializer.validated_data['violent'] != instance.violent:
                instance.violent = serializer.validated_data['violent']
            serializer.save()
        elif instance.user == user:
            if 'content' in serializer.validated_data:
                instance.content = serializer.validated_data['content']
            if 'is_spoiler' in serializer.validated_data:
                instance.is_spoiler = serializer.validated_data['is_spoiler']
            instance.save()
            serializer.instance = instance
        else:
            raise PermissionDenied("Bu müzakirəni yeniləmək üçün icazəniz yoxdur.")

    def perform_destroy(self, instance):
        user = self.request.user
        if instance.user == user or (hasattr(user, 'is_moderator') and user.is_moderator):
            instance.delete()
        else:
            raise PermissionDenied("Bu müzakirəni silmək üçün icazəniz yoxdur.")


@extend_schema(
    tags=["Discussions"],
    summary="Müzakirəyə səs vermək",
    description="Bu endpoint istifadəçiyə verilmiş müzakirəyə müsbət və ya mənfi səs verməyə imkan yaradır. Əgər eyni səs daha əvvəl verilibsə, səs silinir.",
    responses={
        201: VoteSerializer,
        200: VoteSerializer,
        400: OpenApiResponse(description="Eyni səs varsa silinir və ya dəyişdirilir"),
        404: OpenApiResponse(description="Müzakirə tapılmadı")
    }
)
class VoteCreateAPIView(generics.CreateAPIView):
    serializer_class = VoteSerializer
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [DiscussionUserThrottle]

    def perform_create(self, serializer):
        discussion_id = self.kwargs.get('discussion_id')
        try:
            discussion = Discussion.objects.get(id=discussion_id)
        except Discussion.DoesNotExist:
            raise ValidationError("Müzakirə tapılmadı.")
        existing_vote = Vote.objects.filter(user=self.request.user, discussion=discussion).first()
        if existing_vote:
            if existing_vote.vote_type == serializer.validated_data['vote_type']:
                existing_vote.delete()
                raise ValidationError("Səs silindi.")
            else:
                existing_vote.vote_type = serializer.validated_data['vote_type']
                existing_vote.save()
                serializer.instance = existing_vote
                return Response(serializer.data, status=status.HTTP_200_OK)
        serializer.save(user=self.request.user, discussion=discussion)



@extend_schema(
    tags=["Discussions"],
    summary="Yeni hesabat yarat",
    description="İstifadəçilər müzakirələrdə pozucu və ya qaydalara zidd məzmun gördükdə bu endpoint vasitəsilə hesabat yarada bilərlər.",
    responses={
        201: ReportSerializer,
        400: OpenApiResponse(description="Yanlış məlumat"),
    }
)
class ReportCreateAPIView(generics.CreateAPIView):
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [DiscussionUserThrottle]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)



@extend_schema(
    tags=["Discussions"],
    summary="Moderator üçün gözləyən hesabatları siyahıla",
    description="Moderator bu endpoint vasitəsilə hələ baxılmamış hesabatları siyahı şəklində görə bilər.",
    responses={200: ReportSerializer(many=True)}
)
class ReportListAPIView(generics.ListAPIView):
    serializer_class = ReportSerializer
    permission_classes = [IsModerator]
    queryset = Report.objects.filter(status='pending').order_by('-created_at')




@extend_schema(
    tags=["Discussions"],
    summary="Moderator hesabatın statusunu yeniləyir",
    description="Moderator bu endpoint ilə hesabatın statusunu dəyişə bilər. Qəbul edilən status dəyişiklikləri ilə hesabat bağlanmış sayılır.",
    responses={
        200: ReportSerializer,
        400: OpenApiResponse(description="'status' sahəsi tələb olunur")
    }
)
class ReportRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = ReportSerializer
    permission_classes = [IsModerator]
    queryset = Report.objects.all()

    def perform_update(self, serializer):
        if 'status' in serializer.validated_data:
            serializer.instance.status = serializer.validated_data['status']
            if serializer.instance.status != 'pending':
                serializer.instance.resolved_at = timezone.now()
                serializer.instance.resolved_by = self.request.user
            serializer.instance.save()
            serializer.instance = serializer.instance
        else:
            raise ValidationError("Hesabatın yalnız 'status' sahəsi yenilənə bilər.")



@extend_schema(
    tags=["Discussions"],
    summary="İstifadəçiyə aid müzakirələrin siyahısı",
    description="Verilmiş istifadəçi adı üzrə həmin istifadəçinin yaratdığı bütün müzakirələri siyahıla. Axtarış və sıralama dəstəklənir.",
    parameters=[
        OpenApiParameter(name="username", description="İstifadəçi adı", required=True, type=str),
        OpenApiParameter(name="search", description="Məzmun və ya başlıq üzrə axtarış", required=False, type=str),
        OpenApiParameter(name="ordering", description="Sıralama: created_at, upvotes, downvotes, total_votes", required=False, type=str),
    ],
    responses={200: DiscussionSerializer(many=True)}
)
class UserDiscussionsListAPIView(generics.ListAPIView):
    serializer_class = DiscussionSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = ReviewPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = DiscussionFilter
    search_fields = ['title', 'content', 'movie__title']
    ordering_fields = ['created_at', 'upvotes', 'downvotes', 'total_votes']

    def get_queryset(self):
        username = self.kwargs.get('username')
        user = get_object_or_404(CustomUser, username=username)
        queryset = Discussion.objects.annotate(
            upvotes=Count(Case(When(votes__vote_type=1, then=1), output_field=IntegerField())),
            downvotes=Count(Case(When(votes__vote_type=-1, then=1), output_field=IntegerField())),
            total_votes=Sum('votes__vote_type', default=0, output_field=IntegerField())
        )
        return queryset.filter(user=user).order_by('-created_at')





