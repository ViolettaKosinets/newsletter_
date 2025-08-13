import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import EmailValidator

class User(AbstractUser):
    USER_TYPES = (
        ('admin', 'Admin'),
        ('default', 'Default'),
    )

    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPES,
        default='default',
    )

    first_name = models.CharField(max_length=25, blank=False, null=False)
    last_name = models.CharField(max_length=25, blank=True, null=True)

    email = models.EmailField(
        max_length=254,
        blank=True,
        null=True,
        unique=True,
        validators=[EmailValidator()],
    )
    email_verification_code = models.UUIDField(
        default=uuid.uuid4,
        blank=True,
        null=True,
        unique=True
    )

    telegram_id = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        unique=True,
    )
    is_active = models.BooleanField(default=True)
    is_active_tg = models.BooleanField(default=False)

    is_email_available = models.BooleanField(default=False)
    is_tg_available = models.BooleanField(default=False)

    subscribed_to_email = models.BooleanField(default=False)
    subscribed_to_tg = models.BooleanField(default=False)

    is_subscribed = models.BooleanField(default=False)
    

    def get_full_name(self) -> str:
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name

    def __str__(self):
        return self.get_full_name()

