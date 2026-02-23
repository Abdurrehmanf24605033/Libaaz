from django.urls import path
from . import views

urlpatterns = [
    path('place_order/', views.place_order, name='place_order'),
    path('payments/', views.payments, name='payments'),
    path('order_complete/', views.order_complete, name='order_complete'),
    path('status/<str:order_number>/', views.order_status_api, name='order_status_api'),
    path('bank_transfer/<str:order_number>/', views.bank_transfer_instructions, name='bank_transfer_instructions'),
    path('confirm_bank_transfer/<str:order_number>/', views.confirm_bank_transfer, name='confirm_bank_transfer'),
]