import stripe
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from orders.models import Order, Payment
from orders.views import payments as order_payments

# Configure Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY if hasattr(settings, 'STRIPE_SECRET_KEY') else ''


@csrf_exempt
def create_payment_intent(request):
    """Create Stripe payment intent"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        order_id = data.get('order_id')
        
        if not order_id:
            return JsonResponse({'error': 'Order ID required'}, status=400)
        
        order = Order.objects.get(id=order_id, is_ordered=False)
        
        # Create payment intent
        intent = stripe.PaymentIntent.create(
            amount=int(order.order_total * 100),  # Convert to cents
            currency='usd',
            metadata={'order_id': order.id, 'order_number': order.order_number}
        )
        
        return JsonResponse({
            'clientSecret': intent.client_secret,
            'order_id': order.id
        })
    except Order.DoesNotExist:
        return JsonResponse({'error': 'Order not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def stripe_webhook(request):
    """Handle Stripe webhooks"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    webhook_secret = getattr(settings, 'STRIPE_WEBHOOK_SECRET', '')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, webhook_secret
        )
    except ValueError:
        return JsonResponse({'error': 'Invalid payload'}, status=400)
    except stripe.error.SignatureVerificationError:
        return JsonResponse({'error': 'Invalid signature'}, status=400)
    
    # Handle the event — verify payment before confirming order (Blueprint Section 10)
    if event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']
        order_id = payment_intent['metadata'].get('order_id')

        if order_id:
            try:
                order = Order.objects.get(id=order_id, is_ordered=False)
                from orders.views import _finalize_order, _increment_coupon_used
                _finalize_order(
                    user=order.user,
                    order=order,
                    payment_method='stripe',
                    payment_id=payment_intent['id'],
                    status='Completed',
                    cart_items=None,  # Uses user's cart
                )
                _increment_coupon_used(order)
            except Order.DoesNotExist:
                pass

    return JsonResponse({'status': 'success'})
