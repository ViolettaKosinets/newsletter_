"""
URL configuration for user_management project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    RegisterByEmailView, 
    RegisterByTelegramView, 
    UserChangePasswordView,
    GetUserByEmailView, 
    UserInfoView, 
    UserUpdateView, 
    UserIsSubscribedView, 
    SubscriptionToggleView, 
    RequestEmailVerificationView,
    VerifyEmailAndSetTelegramView
)


urlpatterns = [
    path('admin', admin.site.urls),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/register', RegisterByEmailView.as_view(), name='register_by_email'),
    path('api/register/telegram', RegisterByTelegramView.as_view(), name='register_by_telegram'),
    path('api/change_password', UserChangePasswordView.as_view(), name='change_password'),
    path('api/token', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/user/email/<str:email>', GetUserByEmailView.as_view(), name='user_by_email'),
    path('api/user/', UserInfoView.as_view(), name='user_info'),
    path('api/user/update', UserUpdateView.as_view(), name='user_update'),
    path('api/user/is_subscribed', UserIsSubscribedView.as_view(), name='is_subscribed'),
    path('api/user/subscription/toggle', SubscriptionToggleView.as_view(), name='subscription_toggle'),
    path('api/user/verification_code', RequestEmailVerificationView.as_view(), name='create_verification_code'),
    path('user/verify_email', VerifyEmailAndSetTelegramView.as_view(), name='verify_email_and_set_telegram')
]
