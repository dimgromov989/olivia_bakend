from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from cart.utils import GUEST_CART_COOKIE, merge_guest_cart_into_user_cart

from .serializers import RegisterSerializer, UserSerializer


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        return token


@extend_schema(
    summary="Регистрация",
    description="Создаёт нового пользователя по email и телефону.",
    tags=["Авторизация"],
)
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


@extend_schema(
    summary="Вход",
    description="Возвращает JWT access и refresh токены. Гостевая корзина объединяется с корзиной пользователя.",
    tags=["Авторизация"],
    responses={
        200: OpenApiResponse(description="Успешный вход, возвращает access и refresh токены"),
    },
)
class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        merge_guest_cart_into_user_cart(
            serializer.user, request.COOKIES.get(GUEST_CART_COOKIE)
        )
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


@extend_schema(
    summary="Обновить токен",
    description="Обновляет access-токен по refresh-токену.",
    tags=["Авторизация"],
)
class RefreshTokenView(TokenRefreshView):
    permission_classes = [AllowAny]


@extend_schema(
    summary="Профиль пользователя",
    description="Получить или обновить данные текущего пользователя.",
    tags=["Авторизация"],
)
class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
