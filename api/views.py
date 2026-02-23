"""
=============================================================================
AUTH & HEALTH API VIEWS (api/views.py)
=============================================================================

CONCEPT: View Functions
-----------------------
A "view" in Django is a Python function (or class) that receives an HTTP
request and returns an HTTP response. For REST APIs we use Django REST
Framework (DRF), which provides request parsing (JSON body), response
serialization, and decorators like @api_view.

WHY WE USE IT:
- Centralizes auth logic (register, token endpoints) in one module.
- Keeps API contract clear: these endpoints deal with user identity and
  account creation, not products or cart.
"""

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


# ---------------------------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------------------------
# CONCEPT: Liveness probe. Returns simple JSON so load balancers or
# monitoring can verify the app is running without hitting the DB or auth.
# WHY: Needed in production to distinguish "server down" from "app error".
@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


# ---------------------------------------------------------------------------
# REGISTER (POST) - Create new customer account
# ---------------------------------------------------------------------------
# CONCEPT: User registration with email verification.
# - We create an INACTIVE user so they must click the link in the email
#   to activate (reduces fake signups and ensures valid email).
# - We send the same verification email as the web flow so behavior is
#   consistent across web and API (e.g. mobile app).
#
# WHY: API clients (mobile/desktop) need a way to create accounts without
# using the web form. Activation keeps the same security policy as web.
@api_view(["POST"])
def register(request):
    """
    Sprint 1: API register endpoint.
    - Creates an inactive customer account by default
    - Sends activation email (same template as web flow)
    """
    # request.data: DRF parses JSON/form body into a dict. Safer than
    # request.POST for JSON APIs. Use empty dict if no body.
    payload = request.data or {}

    # --- Validation: require essential fields ---
    # We check presence of keys so the client gets a clear error message
    # instead of a 500 when create_user fails.
    required = ["first_name", "last_name", "email", "password"]
    missing = [k for k in required if not payload.get(k)]
    if missing:
        return Response(
            {"detail": f"Missing fields: {', '.join(missing)}"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Normalize email: lowercase and strip. Avoids duplicate accounts
    # for "User@Mail.com" vs "user@mail.com".
    email = str(payload["email"]).strip().lower()
    if Account.objects.filter(email=email).exists():
        return Response({"detail": "Email already registered."}, status=status.HTTP_400_BAD_REQUEST)

    # Django's User model requires a unique username. We derive it from
    # email (part before @) so we don't ask for username in the API.
    username = email.split("@")[0]
    user = Account.objects.create_user(
        first_name=payload["first_name"],
        last_name=payload["last_name"],
        username=username,
        email=email,
        password=payload["password"],
    )
    # Optional phone; role = CUSTOMER for API signups. is_active = False
    # until they click the activation link.
    user.phone_number = str(payload.get("phone_number", "")).strip()
    user.role = Account.Role.CUSTOMER
    user.is_active = False
    user.save()

    # UserProfile: one-to-one with Account. get_or_create avoids errors
    # if profile was already created by a signal. Default image for UI.
    UserProfile.objects.get_or_create(user=user, defaults={"profile_picture": "default/default-user.png"})

    # --- Activation email ---
    # CONCEPT: Secure activation link. We encode user pk in URL (uid) and
    # generate a one-time token tied to the user. When they click the link,
    # the web view verifies uid + token and activates the account.
    # WHY: Proves they own the email without storing a separate password.
    current_site = get_current_site(request)
    mail_subject = "Please activate your account"
    message = render_to_string(
        "accounts/account_verification_email.html",
        {
            "user": user,
            "domain": current_site,
            "uid": urlsafe_base64_encode(force_bytes(user.pk)),  # Safe string from pk
            "token": default_token_generator.make_token(user),   # Time-limited token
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
