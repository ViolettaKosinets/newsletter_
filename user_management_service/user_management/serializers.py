from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.db.models import Q


User = get_user_model()


class UserCreateByEmailSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    password2 = serializers.CharField(write_only=True, required=True)


    class Meta:
        model = User
        fields = ['username', 'password', 'password2', 'email', 'first_name', 'last_name', 'is_email_available']
        extra_kwargs = {
            'is_email_available': {'read_only': True}
        }


    def validate_email(self, value):
        """Проверка формата и уникальности email"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered.")
        return value


    def validate_username(self, value):
        """Проверка уникальности username"""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already taken.")
        return value


    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    

    def create(self, validated_data):
        validated_data.pop('password2') 
        user = User(**validated_data, is_email_available=True)
        user.set_password(validated_data['password'])
        user.save()
        return user
    

class UserCreateByTelegramSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'telegram_id', 'first_name', 'last_name', 'is_active_tg', 'is_tg_available']
        extra_kwargs = {
            'is_active_tg': {'read_only': True},
            'is_tg_available': {'read_only': True}
        }

    
    def validate_username(self, attrs):
        """Проверка уникальности username"""
        if User.objects.filter(username=attrs['username']).exists():
            raise serializers.ValidationError({"username": "Username already taken."})
        return attrs
        
    
    def validate_telegram_id(self, attrs):
        """Проверка уникальности Telegram ID"""
        if User.objects.filter(telegram_id=attrs['telegram_id']).exists():
            raise serializers.ValidationError({"telegram_id": "Telegram ID already linked to another account."})
        return attrs


    def create(self, validated_data):
        user = User(**validated_data, is_active_tg=True, is_tg_available=True)
        user.set_unusable_password()
        user.save()
        return user
    

class UserEmailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['email']
        extra_kwargs = {"email": {"validators": []}}
        

class UserFullNameSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='get_full_name', read_only=True)


    class Meta:
        model = User
        fields = ['email', 'full_name']


class UserInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'telegram_id', 'first_name', 'last_name']
    

class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name']

class UserSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['is_subscribed']


class UserChangePasswordSerializer(serializers.ModelSerializer):
    new_password = serializers.CharField(write_only=True, required=True)
    new_password2 = serializers.CharField(write_only=True, required=True)


    class Meta:
        model = User
        fields = ['username', 'email', 'new_password', 'new_password2']
        extra_kwargs = {
            'username': {'required': False, 'validators': []},
            'email': {'required': False, 'validators': []}
        }


    def validate(self, attrs):
        email = attrs.get('email', '')
        username = attrs.get('username', '')

        if not email and not username:
            raise serializers.ValidationError("Введите email или username для смены пароля.")
        try:
            user = User.objects.get(Q(email=email) | Q(username=username))
            print(user)
            self.instance = user
        except User.DoesNotExist:
            raise serializers.ValidationError("Пользователь с таким email или username не найден.")
        
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({"new_password": "Password fields didn't match."})
        return attrs
    
    def update(self, instance, validated_data):
        instance.set_password(validated_data['new_password'])
        instance.save()
        return instance
    

class UserPublicSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['full_name']

    def get_full_name(self, obj):
        return obj.get_full_name()
