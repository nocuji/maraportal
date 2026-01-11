from django.db import models
from django.conf import settings

class Branch(models.Model):
    kod_cawangan = models.CharField(max_length=50)
    no_daftar_cawangan = models.CharField(max_length=50)
    jenis_cawangan = models.CharField(max_length=4)
    nama_cawangan = models.CharField(max_length=100)

    def __str__(self):
        return self.nama_cawangan

class Profile(models.Model):  
    ROLE_CHOICES = (
        ('member', 'Member'),
        ('manager', 'Branch Manager'),
    )

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL, null=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='member')

    def __str__(self):
        return self.user.ic_number


