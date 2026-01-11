"""
URL configuration for maraportal project.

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
from django.urls import path, include
from django.contrib.auth import views as auth_views
from home.views import dashboard_view, export_members_csv, about_view

urlpatterns = [
    
    path('admin/', admin.site.urls),
    path('', auth_views.LoginView.as_view(template_name='accounts/login.html', redirect_authenticated_user=True), name='home'),
    path('tentang-kami/', about_view, name='about'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('export/members.csv', export_members_csv, name='export_members_csv'),
    path('accounts/', include('accounts.urls')),
    # Password reset routes (built-in)
    path('accounts/password-reset/', auth_views.PasswordResetView.as_view(template_name='accounts/password_reset.html'), name='password_reset'),
    path('accounts/password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='accounts/password_reset_done.html'), name='password_reset_done'),
    path('accounts/reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='accounts/password_reset_confirm.html'), name='password_reset_confirm'),
    path('accounts/reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='accounts/password_reset_complete.html'), name='password_reset_complete'),
    path('daftar/', include('membership.urls')),
    path("__reload__/", include("django_browser_reload.urls")),
]
