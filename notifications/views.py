from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import F
from .models import Notification
from .serializers import NotificationSerializer
from drf_spectacular.utils import extend_schema, OpenApiResponse

@extend_schema(tags=["Notifications"])
class NotificationListAPIView(generics.ListAPIView):
    """
    Aktiv istifadəçinin bütün bildirişlərini siyahıya alır.
    """
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="Bildirişləri siyahıla",
        description="Oturum açmış istifadəçinin bütün bildirişlərini siyahılar.",
        responses={200: NotificationSerializer(many=True)}
    )
    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


@extend_schema(tags=["Notifications"])
class NotificationMarkAsReadAPIView(APIView):
    """
    Müəyyən bir bildirimi və ya bütün bildirişləri oxunmuş kimi işarələyir.
    """
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="Bildirişi oxunmuş kimi işarələ",
        description=(
            "Əgər `pk` URL parametrində verilmişsə, həmin bildiriş oxunmuş kimi qeyd olunur. "
            "Əgər `pk` verilməyibsə, istifadəçinin bütün bildirişləri oxunmuş kimi qeyd olunur."
        ),
        request=None,
        responses={
            200: OpenApiResponse(description="Bildiriş(ler) oxunmuş olaraq işarələndi."),
            404: OpenApiResponse(description="Bildiriş tapılmadı.")
        }
    )
    def post(self, request, *args, **kwargs):
        notification_id = kwargs.get('pk')

        if notification_id:
            try:
                notification = Notification.objects.get(pk=notification_id, recipient=request.user)
                if not notification.is_read:
                    notification.is_read = True
                    notification.save(update_fields=['is_read'])
                    return Response({'detail': 'Bildiriş oxunmuş olaraq işarələndi.'}, status=status.HTTP_200_OK)
                return Response({'detail': 'Bildiriş artıq oxunmuşdur.'}, status=status.HTTP_200_OK)
            except Notification.DoesNotExist:
                return Response({'detail': 'Bildiriş tapılmadı.'}, status=status.HTTP_404_NOT_FOUND)
        else:
            Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
            return Response({'detail': 'Bütün bildirişlər oxunmuş kimi işarələndi.'}, status=status.HTTP_200_OK)


@extend_schema(tags=["Notifications"])
class UnreadNotificationCountAPIView(APIView):
    """
    Aktiv istifadəçinin oxunmamış bildiriş sayını qaytarır.
    """
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="Oxunmamış bildiriş sayını göstər",
        description="Aktiv istifadəçinin oxunmamış bildirişlərinin ümumi sayını qaytarır.",
        responses={200: OpenApiResponse(description="Oxunmamış bildirişlərin sayını qaytarır.")}
    )
    def get(self, request, *args, **kwargs):
        count = Notification.objects.filter(recipient=self.request.user, is_read=False).count()
        return Response({'unread_count': count}, status=status.HTTP_200_OK)