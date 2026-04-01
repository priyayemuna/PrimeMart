from django.shortcuts import render, redirect,get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django import forms
from django.core.paginator import Paginator
from .forms import *
from .models import *
from seller.models import *

def home(request):
    products = Product.objects.prefetch_related('images').all()[:6]
    cart_items = None
    wishlist_product_ids = []
    if request.user.is_authenticated and request.user.role == 'customer':
        cart_items = Cart.objects.filter(customer=request.user.customer)
        wishlist_product_ids = Wishlist.objects.filter(customer=request.user.customer).values_list('product_id', flat=True)
    context = {
        'products': products,
        'cart_items': cart_items,
        'wishlist_product_ids': wishlist_product_ids
    }
    return render(request, 'customer/index.html', context)

def all_products_view(request):
    products_list = Product.objects.prefetch_related('images').all()
    
    q = request.GET.get('q')
    if q:
        products_list = products_list.filter(Q(name__icontains=q) | Q(description__icontains=q))
        
    paginator = Paginator(products_list, 12)
    
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)
    
    cart_items = None
    wishlist_product_ids = []
    if request.user.is_authenticated and request.user.role == 'customer':
        cart_items = Cart.objects.filter(customer=request.user.customer)
        wishlist_product_ids = Wishlist.objects.filter(customer=request.user.customer).values_list('product_id', flat=True)
        
    context = {
        'products': products,
        'cart_items': cart_items,
        'wishlist_product_ids': wishlist_product_ids
    }
    return render(request, 'customer/products_list.html', context)

def search_suggestions(request):
    q = request.GET.get('q', '').strip()
    if not q:
        return JsonResponse({'results': []})
        
    products = Product.objects.filter(Q(name__icontains=q) | Q(description__icontains=q))[:5]
    results = [{'name': p.name, 'url': f"/customer/product/{p.name}/"} for p in products]
    
    return JsonResponse({'results': results})

def user_registration(request):
    if request.method == "POST":
        user_form = CustomerSignUpForm(request.POST)
        profile_form = ProfileForm(request.POST)

        if user_form.is_valid() and profile_form.is_valid():
            user=user_form.save(commit=False)
            user.role='customer'
            user.save()
            profile=profile_form.save(commit=False)
            profile.user=user
            profile.save()
            return redirect('user_login')  
    else:
        user_form=CustomerSignUpForm()
        profile_form=ProfileForm()
    content = {
        'user_form':user_form,
        'profile_form':profile_form,
    }
    return render (request,'customer/signup.html',content)


def user_login(request):
    if request.method == 'POST':
        form = CustomerLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                return redirect('index')   # URL name, not HTML file
            else:
                form.add_error(None, "Invalid username or password")
    else:
        form = CustomerLoginForm()

    return render(request, "customer/login.html", {"form": form})


def customer_logout(request):
    logout(request)    
    return redirect('user_login')

@login_required(login_url='user_login')
def product_details(request, name):
    if request.user.role != 'customer':
        return redirect('user_login')
    product = get_object_or_404(Product, name=name)
    reviews = product.reviews.all().order_by('-review_date')
    
    avg_rating = 0
    if reviews.exists():
        avg_rating = sum(r.rating_value for r in reviews) / reviews.count()
        
    is_wishlisted = False
    if Wishlist.objects.filter(customer=request.user.customer, product=product).exists():
        is_wishlisted = True
        
    form = ReviewForm()
    
    context = {
        'product': product,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'form': form,
        'is_wishlisted': is_wishlisted,
    }
    return render(request,'customer/product_details.html', context)

@login_required(login_url='user_login')
def add_to_cart(request, product_id):
    if request.user.role != 'customer':
        return redirect('user_login')
    customer = request.user.customer   
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = Cart.objects.get_or_create(
        customer=customer,
        product=product
    )
    if not created:
        cart_item.quantity += 1
        messages.success(request, f"Another {product.name} added to your cart!")
    else:
        messages.success(request, f"{product.name} added to your cart!")
        
    cart_item.save()
    return redirect(request.META.get('HTTP_REFERER', 'index'))

@login_required(login_url='user_login') 
def cart_view(request):
    if request.user.role != 'customer':
        return redirect('user_login')
    customer = request.user.customer
    cart_items = Cart.objects.filter(customer=customer)
    total = sum(item.product.price * item.quantity for item in cart_items)
    return render(request,'customer/cart.html',{'cart_items': cart_items,'total_amount': total})

@login_required(login_url='user_login') 
def add_to_wishlist(request, product_id):
    if request.user.role != 'customer':
        return redirect('user_login')
    customer = get_object_or_404(Customer, user=request.user)
    product = get_object_or_404(Product, id=product_id)
    
    wishlist_item = Wishlist.objects.filter(customer=customer, product=product).first()
    if wishlist_item:
        wishlist_item.delete()
        messages.success(request, f"{product.name} removed from your wishlist!")
    else:
        Wishlist.objects.create(customer=customer, product=product)
        messages.success(request, f"{product.name} added to your wishlist!")
        
    return redirect(request.META.get('HTTP_REFERER', 'index'))

@login_required(login_url='user_login') 
def wishlist_view(request):
    if request.user.role != 'customer':
        return redirect('user_login')
    customer = request.user.customer
    wishlist_items = Wishlist.objects.filter(customer=customer)
    wishlist_total = sum(item.product.price for item in wishlist_items)
    return render(request, "customer/wishlist.html", {"wishlist_items": wishlist_items, "wishlist_total": wishlist_total})

@login_required(login_url='user_login')
def update_cart(request, product_id, action):
    if request.user.role != 'customer':
        return redirect('user_login')
    customer = request.user.customer
    cart_item = get_object_or_404(Cart, customer=customer, product_id=product_id)
    if action == 'add':
        cart_item.quantity += 1
        cart_item.save()
    elif action == 'sub':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
    return redirect('cart_view')

@login_required(login_url='user_login')
def remove_from_cart(request, product_id):
    if request.user.role != 'customer':
        return redirect('user_login')
    customer = request.user.customer
    Cart.objects.filter(customer=customer, product_id=product_id).delete()
    return redirect('cart_view')

@login_required(login_url='user_login')
def remove_from_wishlist(request, product_id):
    if request.user.role != 'customer':
        return redirect('user_login')
    customer = request.user.customer
    Wishlist.objects.filter(customer=customer, product_id=product_id).delete()
    return redirect('wishlist_view')

@login_required(login_url='user_login')
def dashboard_view(request):
    if request.user.role != 'customer':
        return redirect('user_login')
    customer = request.user.customer
    orders = Order.objects.filter(customer=customer).order_by('-created_at')
    wishlist_count = Wishlist.objects.filter(customer=customer).count()
    context = {
        'orders': orders,
        'wishlist_count': wishlist_count,
        'customer': customer
    }
    return render(request, 'customer/dashboard.html', context)

@login_required(login_url='user_login')
def profile_view(request):
    if request.user.role != 'customer':
        return redirect('user_login')
    customer = request.user.customer
    if request.method == 'POST':
        user_form = CustomerProfileUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, instance=customer)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('dashboard_view')
    else:
        user_form = CustomerProfileUpdateForm(instance=request.user)
        profile_form = ProfileForm(instance=customer)
    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }
    return render(request, 'customer/profile.html', context)

@login_required(login_url='user_login')
def checkout(request):
    if request.user.role != 'customer':
        return redirect('user_login')
        
    customer = request.user.customer
    cart_items = Cart.objects.filter(customer=customer)
    
    if not cart_items.exists():
        return redirect('cart_view')
        
    total_amount = sum(item.product.price * item.quantity for item in cart_items)
    
    order = Order.objects.create(
        customer=customer,
        total_amount=total_amount,
        status='ordered'
    )
    
    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )
        
    cart_items.delete()
    
    return render(request, 'customer/checkout_success.html', {'order': order})

@login_required(login_url='user_login')
def submit_review(request, product_id):
    if request.user.role != 'customer':
        return redirect('user_login')
        
    product = get_object_or_404(Product, id=product_id)
    customer = request.user.customer
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.customer = customer
            review.product = product
            review.save()
            
    return redirect('product_detail', name=product.name)
