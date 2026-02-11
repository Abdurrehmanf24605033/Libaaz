from django.contrib.sites.shortcuts import get_current_site
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from accounts.models import Account, UserProfile


@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


@api_view(["POST"])
def register(request):
    """
    Sprint 1: API register endpoint.
    - Creates an inactive customer account by default
    - Sends activation email (same template as web flow)
    """
    payload = request.data or {}

    required = ["first_name", "last_name", "email", "password"]
    missing = [k for k in required if not payload.get(k)]
    if missing:
        return Response(
            {"detail": f"Missing fields: {', '.join(missing)}"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    email = str(payload["email"]).strip().lower()
    if Account.objects.filter(email=email).exists():
        return Response({"detail": "Email already registered."}, status=status.HTTP_400_BAD_REQUEST)

    username = email.split("@")[0]
    user = Account.objects.create_user(
        first_name=payload["first_name"],
        last_name=payload["last_name"],
        username=username,
        email=email,
        password=payload["password"],
    )
    user.phone_number = str(payload.get("phone_number", "")).strip()
    user.role = Account.Role.CUSTOMER
    user.is_active = False
    user.save()

    # Ensure profile exists
    UserProfile.objects.get_or_create(user=user, defaults={"profile_picture": "default/default-user.png"})

    # Activation email
    current_site = get_current_site(request)
    mail_subject = "Please activate your account"
    message = render_to_string(
        "accounts/account_verification_email.html",
        {
            "user": user,
            "domain": current_site,
            "uid": urlsafe_base64_encode(force_bytes(user.pk)),
            "token": default_token_generator.make_token(user),
        },
    )
    EmailMessage(mail_subject, message, to=[email]).send(fail_silently=True)

    return Response(
        {
            "detail": "Account created. Please verify your email to activate the account.",
            "email": user.email,
        },
        status=status.HTTP_201_CREATED,
    )

