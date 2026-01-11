from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse

from .forms import MemberApplicationForm, ChildFormSet
from .models import Branch
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.urls import reverse
from django.core.signing import TimestampSigner


def category_selection_view(request):
    return render(request, "membership/category_selection.html")


def registration_success_view(request):
    return render(request, "membership/registration_success.html")


def daftar_view(request):
    # Retrieve category from GET parameters (if present) to pre-fill the form
    category_param = request.GET.get('kategori', '')

    if request.method == "POST":
        form = MemberApplicationForm(request.POST)
        child_formset = ChildFormSet(request.POST)

        if form.is_valid() and child_formset.is_valid():
            parent = form.save()  # Save main form data

            # Enforce single-branch membership per IC
            User = get_user_model()
            ic_number = parent.ic_no

            # Try to resolve branch by code (preferred), else by name+type
            branch_obj = None
            if parent.branch_code:
                branch_obj = Branch.objects.filter(kod_cawangan=parent.branch_code).first()
            if not branch_obj:
                branch_obj = Branch.objects.filter(
                    jenis_cawangan=parent.branch_type,
                    nama_cawangan=parent.branch_name,
                ).first()

            existing_user = User.objects.filter(ic_number=ic_number).first()
            if existing_user:
                if existing_user.branch and branch_obj and existing_user.branch != branch_obj:
                    messages.error(request, "No. KP ini telah berdaftar di cawangan lain. Permohonan ditolak.")
                    active_step = 1
                    return render(request, "membership/daftar.html", {
                        "form": form,
                        "child_formset": child_formset,
                        "active_step": active_step,
                    })
            else:
                # Auto-create account (no approval). Initial password will be set via reset link.
                email = parent.email or ""
                user_kwargs = {
                    "ic_number": ic_number,
                    "email": email,
                }
                # Create with a temporary random password
                tmp_password = User.objects.make_random_password()
                new_user = User.objects.create_user(password=tmp_password, **user_kwargs)
                if branch_obj:
                    new_user.branch = branch_obj
                    new_user.save(update_fields=["branch"])

                # Send password reset email to let user set their own password
                if email:
                    reset_url = request.build_absolute_uri(reverse("password_reset"))
                    verify_token = TimestampSigner().sign(f"verify:{new_user.id}")
                    verify_url = request.build_absolute_uri(reverse("verify_email", args=[verify_token]))
                    try:
                        send_mail(
                            subject="Akaun Muafakat: Tetap Semula Kata Laluan",
                            message=(
                                "Akaun anda telah dicipta. Sila tetapkan kata laluan melalui pautan berikut: "
                                f"{reset_url}\n\nSahkan emel anda di pautan ini: {verify_url}\n\nJika anda tidak memohon, abaikan emel ini."
                            ),
                            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@muafakat"),
                            recipient_list=[email],
                            fail_silently=True,
                        )
                    except Exception:
                        pass

            # Link children to this parent
            child_formset.instance = parent
            child_formset.save()

            messages.success(request, "Permohonan keahlian berjaya dihantar.")
            return redirect("membership:registration_success")
        else:
            messages.error(request, "Sila semak borang — terdapat ralat.")
            # Focus step with errors: consent/spouse/children = step 2; others = step 1
            form_error_fields = set(form.errors.keys())
            step2_fields = {
                "spouse_name", "spouse_ic", "spouse_phone", "spouse_email",
                "spouse_job", "spouse_office_phone",
                "spouse_ic_part1", "spouse_ic_part2", "spouse_ic_part3",
                "consent",
            }
            if child_formset.errors or (form_error_fields & step2_fields):
                active_step = 2
            else:
                active_step = 1
    else:
        initial_data = {}
        if category_param:
            initial_data['category'] = category_param

        form = MemberApplicationForm(initial=initial_data)
        child_formset = ChildFormSet()
        active_step = 1

    return render(
        request,
        "membership/daftar.html",
        {
            "form": form,
            "child_formset": child_formset,
            "active_step": active_step,
        },
    )


def branches_api(request):
    """Return list of branch names filtered by jenis_cawangan.

    GET /daftar/api/branches/?jenis=MRSM
    Response: { "branches": ["MRSM Taiping", "MRSM Kota Bharu", ...] }
    """
    jenis = request.GET.get("jenis")
    if not jenis:
        return JsonResponse({"branches": []})

    names = list(
        Branch.objects
        .filter(jenis_cawangan=jenis)
        .order_by("nama_cawangan")
        .values_list("nama_cawangan", flat=True)
    )
    return JsonResponse({"branches": names})


