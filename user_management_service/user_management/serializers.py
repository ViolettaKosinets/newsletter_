from rest_framework import serializers
from django.contrib.auth import get_user_model


User = get_user_model()


class UserCreateByEmailSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ['username', 'password', 'password2', 'email', 'first_name', 'last_name']


    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    

    def create(self, validated_data):
        user = User.objects.create(
            username=validated_data['username'],
            email=validated_data['email'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name']
        )
        user.set_password(validated_data['password'])
        user.save()
        return user
    

class UserCreateByTelegramSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'telegram_id', 'first_name', 'last_name', 'is_active_tg', 'is_tg_available']

    
    def validate(self, attrs):
        if User.objects.filter(username=attrs['username']).exists():
            raise serializers.ValidationError({"username": "Username already taken."})
        if User.objects.filter(telegram_id=attrs['telegram_id']).exists():
            raise serializers.ValidationError({"telegram_id": "Telegram ID already linked to another account."})
        return attrs


    def create(self, validated_data):
        user = User.objects.create(
            username=validated_data['username'],
            telegram_id=validated_data['telegram_id'],
            first_name=validated_data['first_name'],
            last_name=validated_data.get('last_name'),
            is_active_tg=True,
            is_tg_available=True
        )
        user.set_unusable_password()
        user.save()
        return user
    

class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

    def update(self, user, validated_data):
        user.username = validated_data.get('username', user.username)
        user.email = validated_data.get('email', user.email)
        user.first_name = validated_data.get('first_name', user.first_name)
        user.last_name = validated_data.get('last_name', user.last_name)
        user.save()
        return user
    

class UserPublicSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['full_name']

    def get_full_name(self, obj):
        return obj.get_full_name()
