import os
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from django.shortcuts import get_object_or_404
from .serializers import UserCreateByEmailSerializer, UserCreateByTelegramSerializer, UserUpdateSerializer, UserPublicSerializer
from .models import User
from .permission import HasInternalServiceToken
from kafka import KafkaProducer
import json

class RegisterByEmailView(generics.CreateAPIView):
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

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            "user": UserCreateByEmailSerializer(user, context=self.get_serializer_context()).data,
            "message": "User created successfully"
        }, status=status.HTTP_201_CREATED)
    

class RegisterByTelegramView(generics.CreateAPIView):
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

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            "user": UserCreateByTelegramSerializer(user, context=self.get_serializer_context()).data,
            "message": "User created successfully"
        }, status=status.HTTP_201_CREATED)


class UserByEmailView(APIView):
    permission_classes = [HasInternalServiceToken]

    def get(self, request, email):
        user = get_object_or_404(User, email=email)
        serializer = UserPublicSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class UserInfoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name
        }, status=status.HTTP_200_OK)
    

class UserUpdateView(APIView):
    """
    Обновление информации о пользователе.
    Поля:
    - username: Логин пользователя.
    - email: Email пользователя.
    - first_name: Имя.
    - last_name: Фамилия.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(request=UserUpdateSerializer, responses=UserUpdateSerializer)
    def patch(self, request, *args, **kwargs):
        user = request.user
        serializer = UserUpdateSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            "user": UserUpdateSerializer(user).data,
            "message": "User updated successfully"
        }, status=status.HTTP_200_OK)


class UserIsSubscribedView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            "is_subscribed": user.is_subscribed
        }, status=status.HTTP_200_OK)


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
