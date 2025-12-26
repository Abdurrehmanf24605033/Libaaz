from category.models import Category 
from django.shortcuts import render
from store.models import Product, ReviewRating
from category.models import Category
from django.contrib.auth.decorators import login_required



def home(request):
    products = Product.objects.all().filter(is_available=True).order_by('created_date')
    categories = Category.objects.all()
    # Get the reviews
    reviews = None
    for product in products:
        reviews = ReviewRating.objects.filter(product_id=product.id, status=True)

    context = {
        'products': products,
        'reviews': reviews,
        'Categories': categories ,
    }
    return render(request, 'home.html', context)

def shop(request):
    products = Product.objects.all().filter(is_available=True)
    categories = Category.objects.all()

    context = {
        'products' : products ,
        'categories': categories,
    }
    return render(request, 'shop.html' , context)

def wishlist(request):
    return render(render, 'wishlist.html')
def login_register(request):
    return render(render, 'login-register.html')
def details(request):
    return render(render, 'details.html')
def compare(request):
    return render(render, 'compare.html')
def checkout(request):
    return render(render, 'checkout.html')
def accounts(request):
    return render(render, 'accounts.html')

