from django.contrib.auth.base_user import BaseUserManager

class CustomUserManager(BaseUserManager):
    """
    Custom user manager where ic_number is the unique identifiers
    for authentication instead of usernames.
    """
    def create_user(self, ic_number, email, password, **extra_fields):
        """
        Create and save a User with the given ic_number, email and password.
        """
        if not ic_number:
            raise ValueError('The IC Number must be set')
        if not email:
            raise ValueError('The Email must be set')
        
        email = self.normalize_email(email)
        user = self.model(ic_number=ic_number, email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, ic_number, email, password, **extra_fields):
        """
        Create and save a Superuser with the given ic_number, email and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_email_verified', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(ic_number, email, password, **extra_fields)
