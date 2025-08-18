import uuid
import os
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from .serializers import (
    UserCreateByEmailSerializer, 
    UserCreateByTelegramSerializer,  
    UserFullNameSerializer,
    UserEmailSerializer, 
    UserInfoSerializer, 
    UserUpdateSerializer, 
    UserSubscriptionSerializer,
    UserChangePasswordSerializer,
    VeryfyEmailAndSetTelegramSerializer
)
from .models import User
from .permission import HasInternalServiceToken
from kafka import KafkaProducer
import json


class BaseRegisterView(generics.CreateAPIView):
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(
            UserInfoSerializer(serializer.instance).data,
            status=status.HTTP_201_CREATED
        )
    

class UserObjectMixin:
    def get_object(self):
        return self.request.user
    

class RegisterByEmailView(BaseRegisterView):
    """
    Регистрация нового пользователя.
    Поля:
    - username: Логин пользователя.
    - password: Пароль.
    - password2: Подтверждение пароля.
    - email: Email пользователя.
    - first_name: Имя.
    - last_name: Фамилия.
    """
    serializer_class = UserCreateByEmailSerializer
    

class RegisterByTelegramView(BaseRegisterView):
    permission_classes = [HasInternalServiceToken]
    """
    Регистрация нового пользователя через Telegram.
    Поля:
    - username: Логин пользователя.
    - telegram_id: ID пользователя в Telegram.
    - first_name: Имя.
    - last_name: Фамилия.
    """
    serializer_class = UserCreateByTelegramSerializer


class GetUserByEmailView(generics.RetrieveAPIView):
    permission_classes = [HasInternalServiceToken]
    serializer_class = UserFullNameSerializer
    queryset = User.objects.all()
    lookup_field = 'email'


class UserInfoView(UserObjectMixin, generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserInfoSerializer
    

class UserUpdateView(UserObjectMixin, generics.UpdateAPIView):
    """
    Обновление информации о пользователе.
    Поля:
    - username: Логин пользователя.
    - first_name: Имя.
    - last_name: Фамилия.
    """
    serializer_class = UserUpdateSerializer
    permission_classes = [IsAuthenticated]


class UserIsSubscribedView(UserObjectMixin, generics.RetrieveAPIView):
    """
    Просмотр текущего статуса подписки пользователя
    """
    serializer_class = UserSubscriptionSerializer
    permission_classes = [IsAuthenticated]


class SubscriptionToggleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        # Переключение статуса подписки
        user.is_subscribed = not user.is_subscribed
        user.save()

        # Подготовка сообщения
        message = {
            "email": user.email,
            "subscription_status": user.is_subscribed
        }

        # Отправка сообщения в Kafka
        producer = KafkaProducer(
            bootstrap_servers=os.getenv('KAFKA_BOOTSTRAP_SERVERS'),
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        producer.send(os.getenv('KAFKA_TOPIC'), message)
        producer.close()

        return Response({
            "message": "Subscription status toggled successfully",
            "subscription_status": user.is_subscribed
        }, status=status.HTTP_200_OK)
    

class UserChangePasswordView(APIView):
    serializer_class = UserChangePasswordSerializer


    def patch(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Password changed successfully"}, status=status.HTTP_200_OK)


class RequestEmailVerificationView(generics.GenericAPIView):
    permission_classes = [HasInternalServiceToken]
    serializer_class = UserEmailSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)


        email = serializer.validated_data['email']
        user = User.objects.get(email=email)

        user.email_verification_code = uuid.uuid4()
        user.save()
        
        # В ответ отправляем данные в mailer_service
        return Response({
            "user_id": user.id, 
            "email": user.email, 
            "verification_code": str(user.email_verification_code)
        }, status=status.HTTP_200_OK)


class VerifyEmailAndSetTelegramView(generics.GenericAPIView):
    serializer_class = VeryfyEmailAndSetTelegramSerializer

    def get(self, request):
        serializer = self.get_serializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Email verified and Telegram ID set successfully."}, status=status.HTTP_200_OK)