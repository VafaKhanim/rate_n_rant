from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle
from django.db.models import Q, F, Count
from django.shortcuts import get_object_or_404
from .models import List, ListLike
from .serializers import ListSerializer
from core.permissions import IsCuratorOrReadOnly, IsOwnerOrModerator
from core.pagination import ReviewPagination
from rest_framework.exceptions import PermissionDenied
from drf_spectacular.utils import extend_schema, OpenApiResponse


# Rate Limiting üçün
class ListAnonThrottle(AnonRateThrottle):
    scope = 'list_anon'


class ListUserThrottle(UserRateThrottle):
    scope = 'list_user'


class ListLikeUserThrottle(UserRateThrottle):
    scope = 'list_like_user'


class ListListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ListSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsCuratorOrReadOnly]
    pagination_class = ReviewPagination
    throttle_classes = [ListAnonThrottle, ListUserThrottle]

    @extend_schema(
        request=ListSerializer,
        responses={200: ListSerializer(many=True)},
        description="İstifadəçinin öz siyahılarını və ümumi açıq siyahıları list və ya yeni siyahı yaratmaq.",
        tags=['Lists']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        request=ListSerializer,
        responses={201: ListSerializer},
        description="Yeni siyahı yaratmaq üçün endpoint.",
        tags=['Lists']
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

    def get_queryset(self):
        queryset = List.objects.all().annotate(like_count=Count('likes'))
        user = self.request.user
        if user.is_authenticated:
            return queryset.filter(Q(user=user) | Q(is_private=False)).order_by('-created_at')
        else:
            return queryset.filter(is_private=False).order_by('-created_at')

    def perform_create(self, serializer):
        user = self.request.user
        if user.role == 'curator':
            serializer.save(user=user, is_curator_list=True)
        else:
            serializer.save(user=user)


class ListRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ListSerializer
    permission_classes = [IsOwnerOrModerator]
    throttle_classes = [ListUserThrottle]

    @extend_schema(
        responses={200: ListSerializer},
        description="Siyahını əldə etmək, yeniləmək və ya silmək üçün endpoint.",
        tags=['Lists']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        request=ListSerializer,
        responses={200: ListSerializer},
        description="Siyahını yeniləmək üçün endpoint. `is_curator_list` sahəsini yalnız küratorlar dəyişə bilər.",
        tags=['Lists']
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @extend_schema(
        request=ListSerializer,
        responses={200: ListSerializer},
        description="Siyahını qismən yeniləmək üçün endpoint.",
        tags=['Lists']
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @extend_schema(
        responses={204: OpenApiResponse(description="Siyahı uğurla silindi.")},
        description="Siyahını silmək üçün endpoint.",
        tags=['Lists']
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)

    def get_queryset(self):
        queryset = List.objects.all().annotate(like_count=Count('likes'))
        user = self.request.user
        if user.is_authenticated:
            return queryset.filter(Q(user=user) | Q(is_private=False))
        else:
            return queryset.filter(is_private=False)

    def perform_update(self, serializer):
        instance = self.get_object()
        user = self.request.user

        if instance.user != user and user.role != 'curator':
            raise PermissionDenied("Bu siyahını redaktə etmək üçün icazəniz yoxdur.")

        if 'is_curator_list' in serializer.validated_data and user.role != 'curator':
            raise PermissionDenied("`is_curator_list` sahəsini yalnız küratorlar redaktə edə bilər.")

        serializer.save()



class ListLikeAPIView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ListLikeUserThrottle]
    queryset = List.objects.all()

    @extend_schema(
        responses={
            201: OpenApiResponse(description='List bəyənildi.'),
            200: OpenApiResponse(description='Bəyənmə ləğv edildi.')
        },
        description="İstifadəçi siyahını bəyənir və ya bəyənməni ləğv edir.",
        tags=['Lists']
    )
    def post(self, request, *args, **kwargs):
        list_obj = self.get_object()
        user = request.user

        list_like, created = ListLike.objects.get_or_create(user=user, list=list_obj)

        if created:
            list_obj.like_count = F('like_count') + 1
            list_obj.save(update_fields=['like_count'])
            return Response({'detail': 'List bəyənildi.'}, status=status.HTTP_201_CREATED)
        else:
            list_like.delete()
            list_obj.like_count = F('like_count') - 1
            list_obj.save(update_fields=['like_count'])
            return Response({'detail': 'Bəyənmə ləğv edildi.'}, status=status.HTTP_200_OK)


class LikedListsListAPIView(generics.ListAPIView):
    serializer_class = ListSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = ReviewPagination
    throttle_classes = [ListUserThrottle]

    @extend_schema(
        responses={200: ListSerializer(many=True)},
        description="İstifadəçinin bəyəndiyi siyahıların siyahısı.",
        tags=['Lists']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        user = self.request.user
        return List.objects.filter(likes__user=user)


class RecommendationListsAPIView(generics.ListAPIView):
    serializer_class = ListSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = ReviewPagination
    throttle_classes = [ListAnonThrottle, ListUserThrottle]

    @extend_schema(
        responses={200: ListSerializer(many=True)},
        description="Tövsiyə olunan siyahıların siyahısı.",
        tags=['Lists']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        queryset = List.objects.filter(is_private=False).annotate(total_likes=Count('likes'))
        return queryset.filter(
            Q(is_curator_list=True) |
            Q(user__is_verified=True) |
            Q(user__role='curator')
        ).order_by('-total_likes', '-created_at')


