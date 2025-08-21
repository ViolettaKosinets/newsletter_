import uuid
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


    def create(self, validated_data):
        user = User(**validated_data, is_active_tg=True, is_tg_available=True)
        user.set_unusable_password()
        user.save()
        return user
    

class UserEmailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['email', 'email_verification_code']
        extra_kwargs = {
            "email": {"validators": []},
            "email_verification_code": {"read_only": True}       
        }

    
    def validate_email(self, value):
        try:
            user = User.objects.get(email=value)
            self.instance = user
        except User.DoesNotExist:
            raise serializers.ValidationError("Пользователь с таким кодом верификации не найден.")
        return value
    

    def update(self, instance, validate_data):
        instance.email_verification_code = uuid.uuid4()
        instance.save()
        return instance
        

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
    

class VeryfyEmailAndSetTelegramSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['email_verification_code', 'telegram_id', 'is_active_tg', 'is_tg_available']
        extra_kwargs = {
            'email_verification_code': {'validators': []},
            'is_active_tg': {'read_only': True},
            'is_tg_available': {'read_only': True}
        }


    def validate(self, attrs):
        try:
            user = User.objects.get(email_verification_code=attrs['email_verification_code'])
            self.instance = user
        except User.DoesNotExist:
            raise serializers.ValidationError("Пользователь с таким кодом верификации не найден.")
        return attrs


    def update(self, instance, validated_data):
        instance.telegram_id = validated_data['telegram_id']
        instance.is_active_tg = True
        instance.is_tg_available = True
        instance.email_verification_code = None
        instance.save()
        return instance
    

class UserPublicSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['full_name']

    def get_full_name(self, obj):
        return obj.get_full_name()
