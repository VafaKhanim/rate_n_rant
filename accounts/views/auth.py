from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse

from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.core.mail import send_mail
from django.conf import settings
from rest_framework_simplejwt.views import TokenRefreshView
from django.core.exceptions import ValidationError as DjangoValidationError # Django'nun ValidationError'ını import et

from django.contrib.auth.hashers import check_password

from django.utils.encoding import force_str
from accounts.models import CustomUser
from accounts.serializers.auth import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    LogoutSerializer,
    LoginSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
)
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle # Rate Limiting üçün

# Rate Limiting üçün xüsusi scope-lar
class AuthAnonThrottle(AnonRateThrottle):
    scope = 'auth_anon'

class AuthUserThrottle(UserRateThrottle):
    scope = 'auth_user'


class UserRegistrationView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [AuthAnonThrottle] # Rate Limiting əlavə edildi

    @extend_schema(
        request=UserRegistrationSerializer,
        responses={201: UserProfileSerializer},
        description = "Register üçün endpoint.",
        tags = ['Auth']
    )
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            self._send_verification_email(user)
            return Response(
                {
                    'message': 'Hesab yaradıldı. Email təsdiqi göndərildi.',
                    'user': UserProfileSerializer(user, context={'request': request}).data
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def _send_verification_email(self, user):
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        verification_link = f"{settings.FRONTEND_URL}/verify-email/{uid}/{token}/"

        send_mail(
            subject='Email Təsdiqi',
            message=f'Hesabınızı təsdiqləmək üçün linkə klikləyin: {verification_link}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )


class VerifyEmailView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [AuthAnonThrottle] # Rate Limiting əlavə edildi

    @extend_schema(
        parameters=[
            OpenApiParameter(name="uidb64", type=str, location=OpenApiParameter.PATH, description="User ID encoded"),
            OpenApiParameter(name="token", type=str, description="Verification token"),
        ],
        responses={200: OpenApiResponse(description="Email verified successfully")},
        description="Hesab təsdiqi üçün endpoint.",
        tags=['Auth']
    )

    def get(self, request, uidb64, token):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = CustomUser.objects.get(pk=uid)
        except (TypeError, ValueError, DjangoValidationError, OverflowError, CustomUser.DoesNotExist):
            user = None

        if user is not None and default_token_generator.check_token(user, token):
            user.is_activated = True
            user.save()
            return Response({'message': 'Email təsdiq edildi, hesab aktivdir.'}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Təsdiq linki etibarsız və ya vaxtı keçmişdir.'}, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [AuthAnonThrottle] # Rate Limiting əlavə edildi

    @extend_schema(
        request=LoginSerializer,
        responses={200: LoginSerializer},
        description="Login üçün endpoint.",
        tags=['Auth']
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.save()
            return Response(data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [AuthUserThrottle] # Rate Limiting əlavə edildi

    @extend_schema(
        request=LogoutSerializer,
        responses={204: None},
        description="Logout üçün endpoint.",
        tags=['Auth']
    )
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Çıxış edildi."}, status=status.HTTP_204_NO_CONTENT)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomTokenRefreshView(TokenRefreshView):
    throttle_classes = [AuthAnonThrottle] # Rate Limiting əlavə edildi (Anonim üçün)
    @extend_schema(
        request=None,
        responses={200: 'application/json'},
        description="Token Refresh üçün endpoint.",
        tags=['Auth']
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [AuthAnonThrottle] # Rate Limiting əlavə edildi

    @extend_schema(
        request=PasswordResetRequestSerializer,
        responses={200: 'Şifrə sıfırlama emaili göndərildi.'},
        description="Şifrə yeniləmə sorğusu üçün endpoint.",
        tags=['Auth']
    )
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']
        try:
            user = CustomUser.objects.get(email=email)
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            reset_link = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}/"

            send_mail(
                subject='Şifrəni sıfırla',
                message=f"Yeni şifrə təyin etmək üçün link: {reset_link}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
            return Response({'message': 'Şifrə sıfırlama linki emailə göndərildi.'})
        except CustomUser.DoesNotExist:
            return Response({'error': 'Bu email ilə istifadəçi tapılmadı.'}, status=404)


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [AuthAnonThrottle] # Rate Limiting əlavə edildi

    @extend_schema(
        request=PasswordResetConfirmSerializer,
        responses={200: 'Şifrə uğurla yeniləndi.'},
        description="Şifrə yeniləmə təsdiqi üçün endpoint.",
        tags=['Auth']
    )
    def post(self, request, uidb64, token):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        password = serializer.validated_data.get('password')
        password2 = serializer.validated_data.get('password2')


        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = CustomUser.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
            return Response({'error': 'Link etibarsızdır'}, status=400)

        if not default_token_generator.check_token(user, token):
            return Response({'error': 'Token etibarsız və ya vaxtı keçmişdir'}, status=400)

        # Yeni şifrə əvvəlki şifrə ilə eynidir yoxlama
        if check_password(password, user.password):
            return Response({'error': 'Yeni şifrə əvvəlki şifrə ilə eyni ola bilməz.'}, status=400)


        user.set_password(password)
        user.save()
        return Response({'message': 'Şifrə uğurla yeniləndi.'})