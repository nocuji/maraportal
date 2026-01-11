from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.core.signing import TimestampSigner, BadSignature, SignatureExpired
from django.contrib.auth import get_user_model

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    
    return render(request, 'accounts/login.html', {'form': form})

def verify_email_view(request, token: str):
    signer = TimestampSigner()
    try:
        value = signer.unsign(token, max_age=60*60*24*7)  # 7 days
        # value format: "verify:<user_id>"
        if not value.startswith("verify:"):
            return render(request, 'accounts/verify_email.html', {"status": "invalid"})
        user_id = int(value.split(":", 1)[1])
        User = get_user_model()
        user = User.objects.filter(id=user_id).first()
        if not user:
            return render(request, 'accounts/verify_email.html', {"status": "not_found"})
        if not user.is_email_verified:
            user.is_email_verified = True
            user.save(update_fields=["is_email_verified"])
        return render(request, 'accounts/verify_email.html', {"status": "ok"})
    except SignatureExpired:
        return render(request, 'accounts/verify_email.html', {"status": "expired"})
    except BadSignature:
        return render(request, 'accounts/verify_email.html', {"status": "invalid"})
