
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from membership.models import Application
from .models import Profile
from django.http import HttpResponse
import csv

def home_view(request):
    return render(request, 'home.html')

def about_view(request):
    return render(request, 'about.html')

@login_required
def dashboard_view(request):
    user = request.user
    apps_qs = Application.objects.all()

    # Role-based filtering
    if user.is_superuser:
        # HQ admin: see everything
        pass
    else:
        profile = Profile.objects.filter(user=user).first()
        if profile and profile.role == 'manager' and profile.branch:
            # Branch admin: only their branch
            apps_qs = apps_qs.filter(branch_name=profile.branch.nama_cawangan)
        else:
            # Member: only their own application by IC
            apps_qs = apps_qs.filter(ic_no=user.ic_number)

    return render(request, 'dashboard.html', {
        'applications': apps_qs.order_by('-created_at')[:100],
    })

@login_required
def export_members_csv(request):
    user = request.user
    apps_qs = Application.objects.all()
    if not user.is_superuser:
        profile = Profile.objects.filter(user=user).first()
        if profile and profile.role == 'manager' and profile.branch:
            apps_qs = apps_qs.filter(branch_name=profile.branch.nama_cawangan)
        else:
            apps_qs = apps_qs.filter(ic_no=user.ic_number)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="members.csv"'
    writer = csv.writer(response)
    writer.writerow(['Tarikh', 'Nama', 'No KP', 'Cawangan', 'Emel', 'Telefon'])
    for a in apps_qs.order_by('-created_at'):
        writer.writerow([
            a.created_at.strftime('%Y-%m-%d %H:%M'),
            a.full_name,
            a.ic_no,
            a.branch_name,
            a.email,
            a.phone_mobile,
        ])
    return response
