from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [
    path('stripe/create-intent/', views.create_payment_intent, name='create_payment_intent'),
    path('stripe/webhook/', views.stripe_webhook, name='stripe_webhook'),
]
