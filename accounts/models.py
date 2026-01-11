from django.db import models
from django.contrib.auth.models import AbstractUser
from .managers import CustomUserManager

class User(AbstractUser):
    username = None
    ic_number = models.CharField(max_length=20, unique=True, verbose_name='No. Kad Pengenalan')
    email = models.EmailField(unique=True, verbose_name='Emel')
    phone_number = models.CharField(max_length=20, blank=True, verbose_name='No. Telefon')
    
    # Link to Branch in membership app
    branch = models.ForeignKey(
        'membership.Branch', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='users',
        verbose_name='Cawangan'
    )
    
    is_email_verified = models.BooleanField(default=False, verbose_name='Emel Disahkan')

    USERNAME_FIELD = 'ic_number'
    REQUIRED_FIELDS = ['email']

    objects = CustomUserManager()

    def __str__(self):
        return self.ic_number
