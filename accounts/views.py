from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone
from decimal import Decimal
import razorpay
import os

from .models import User, VendorProfile, Product, Cart, CartItem, Order, OrderItem
from .forms import (
    CustomerRegistrationForm,
    CustomerLoginForm,
    VendorRegistrationForm,
    VendorProfileForm,
    VendorLoginForm,
    ProductForm,
    CartItemForm,
    OrderCheckoutForm
)


def dashboard(request):
    """Main dashboard showing both Customer and Vendor zones"""
    return render(request, 'accounts/dashboard.html')


def customer_register(request):
    """Customer registration view - instant approval"""
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Auto-login customer after registration
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created and you are logged in.')
            return redirect('customer_dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = CustomerRegistrationForm()
    
    return render(request, 'accounts/customer_register.html', {'form': form})


def customer_login(request):
    """Customer login view"""
    if request.user.is_authenticated and request.user.role == 'customer':
        return redirect('customer_dashboard')
    
    if request.method == 'POST':
        form = CustomerLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user and user.role == 'customer':
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name}!')
                return redirect('customer_dashboard')
            else:
                messages.error(request, 'Invalid credentials for customer account.')
    else:
        form = CustomerLoginForm()
    
    return render(request, 'accounts/customer_login.html', {'form': form})


@login_required(login_url='dashboard')
def customer_dashboard(request):
    """Customer dashboard view"""
    if request.user.role != 'customer':
        return redirect('dashboard')
    
    return render(request, 'accounts/customer_dashboard.html')


def vendor_register(request):
    """Vendor registration view - requires approval"""
    if request.method == 'POST':
        user_form = VendorRegistrationForm(request.POST)
        profile_form = VendorProfileForm(request.POST)
        
        if user_form.is_valid() and profile_form.is_valid():
            # Create vendor user
            user = user_form.save()
            
            # Create vendor profile with pending status
            vendor_profile = profile_form.save(commit=False)
            vendor_profile.user = user
            vendor_profile.save()
            
            # Store vendor ID in session for pending page
            request.session['latest_vendor_id'] = vendor_profile.id
            request.session['vendor_email'] = user.email
            
            messages.success(
                request,
                'Vendor registration successful! Your application is pending admin approval. '
                'You will receive an email notification once approved.'
            )
            # Redirect to pending with success flag
            return redirect('vendor_pending_after_registration')
        else:
            for form in [user_form, profile_form]:
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f"{field}: {error}")
    else:
        user_form = VendorRegistrationForm()
        profile_form = VendorProfileForm()
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'accounts/vendor_register.html', context)


def vendor_login(request):
    """Vendor login view - only approved vendors can login"""
    if request.user.is_authenticated and request.user.role == 'vendor':
        return redirect('vendor_dashboard')
    
    if request.method == 'POST':
        form = VendorLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user and user.role == 'vendor':
                # Check if vendor is approved
                try:
                    vendor_profile = user.vendor_profile
                    if vendor_profile.is_approved:
                        login(request, user)
                        messages.success(request, f'Welcome back, {vendor_profile.company_name}!')
                        return redirect('vendor_dashboard')
                    else:
                        messages.error(
                            request,
                            'Your vendor application is still pending admin approval. '
                            'Please try again later.'
                        )
                except VendorProfile.DoesNotExist:
                    messages.error(request, 'Vendor profile not found.')
            else:
                messages.error(request, 'Invalid credentials for vendor account.')
    else:
        form = VendorLoginForm()
    
    return render(request, 'accounts/vendor_login.html', {'form': form})


def vendor_pending(request):
    """Page showing pending vendor application status"""
    # If user is logged in and is a vendor, check approval status
    if request.user.is_authenticated and request.user.role == 'vendor':
        try:
            vendor_profile = request.user.vendor_profile
            if vendor_profile.is_approved:
                messages.success(request, 'Congratulations! Your vendor application has been approved!')
                return redirect('vendor_dashboard')
        except VendorProfile.DoesNotExist:
            pass
    
    return render(request, 'accounts/vendor_pending.html')


def vendor_pending_after_registration(request):
    """Page showing pending vendor application status with success notification after registration"""
    # Get the most recent pending/approved vendor from session or latest in DB
    pending_vendor = None
    is_approved = False
    
    # If user is logged in and is a vendor, check their status
    if request.user.is_authenticated and request.user.role == 'vendor':
        try:
            vendor_profile = request.user.vendor_profile
            pending_vendor = vendor_profile
            if vendor_profile.is_approved:
                messages.success(request, 'Congratulations! Your vendor application has been approved! You can now login.')
                return redirect('vendor_dashboard')
        except VendorProfile.DoesNotExist:
            pass
    else:
        # For non-authenticated users, try to get the latest pending vendor from session
        # This is set after registration
        latest_vendor_id = request.session.get('latest_vendor_id')
        if latest_vendor_id:
            try:
                pending_vendor = VendorProfile.objects.get(id=latest_vendor_id)
                if pending_vendor.is_approved:
                    messages.success(request, 'Congratulations! Your vendor application has been approved! Please login to access your dashboard.')
                    is_approved = True
                    # Redirect to login after showing message
                    return redirect('vendor_login')
            except VendorProfile.DoesNotExist:
                pass
    
    return render(request, 'accounts/vendor_pending_after_registration.html', {
        'is_approved': is_approved,
        'pending_vendor': pending_vendor
    })


@login_required(login_url='dashboard')
def vendor_dashboard(request):
    """Vendor dashboard view - only for approved vendors"""
    if request.user.role != 'vendor':
        return redirect('dashboard')
    
    try:
        vendor_profile = request.user.vendor_profile
        if not vendor_profile.is_approved:
            messages.warning(request, 'Your vendor account is not approved yet.')
            return redirect('vendor_pending')
    except VendorProfile.DoesNotExist:
        return redirect('dashboard')
    
    # Get product count and other stats
    products_count = Product.objects.filter(vendor=vendor_profile).count()
    
    # Get orders count - orders that contain items from this vendor's products
    orders_count = Order.objects.filter(
        items__product__vendor=vendor_profile
    ).distinct().count()
    
    return render(request, 'accounts/vendor_dashboard.html', {
        'vendor_profile': vendor_profile,
        'products_count': products_count,
        'orders_count': orders_count,
    })


def logout_view(request):
    """Logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('dashboard')


# ============================================================================
# VENDOR PRODUCT MANAGEMENT VIEWS
# ============================================================================

@login_required(login_url='vendor_login')
@login_required(login_url='vendor_login')
def vendor_add_product(request):
    """Vendor add product view"""
    if request.user.role != 'vendor':
        return redirect('dashboard')
    
    try:
        vendor_profile = request.user.vendor_profile
        if not vendor_profile.is_approved:
            messages.error(request, 'Your vendor account must be approved to add products.')
            return redirect('vendor_dashboard')
    except VendorProfile.DoesNotExist:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.vendor = vendor_profile
            product.save()
            messages.success(
                request,
                f'Product "{product.name}" added successfully! It will appear after admin approval.'
            )
            return redirect('vendor_products')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ProductForm()
    
    return render(request, 'accounts/vendor_add_product.html', {'form': form})


@login_required(login_url='vendor_login')
def vendor_products(request):
    """Vendor view their products"""
    if request.user.role != 'vendor':
        return redirect('dashboard')
    
    try:
        vendor_profile = request.user.vendor_profile
    except VendorProfile.DoesNotExist:
        return redirect('dashboard')
    
    products = Product.objects.filter(vendor=vendor_profile).order_by('-created_at')
    
    context = {
        'products': products,
        'vendor_profile': vendor_profile
    }
    return render(request, 'accounts/vendor_products.html', context)


@login_required(login_url='vendor_login')
def vendor_edit_product(request, product_id):
    """Vendor edit product view"""
    if request.user.role != 'vendor':
        return redirect('dashboard')
    
    try:
        vendor_profile = request.user.vendor_profile
    except VendorProfile.DoesNotExist:
        return redirect('dashboard')
    
    product = get_object_or_404(Product, id=product_id, vendor=vendor_profile)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'Product "{product.name}" updated successfully!')
            return redirect('vendor_products')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'accounts/vendor_edit_product.html', {
        'form': form,
        'product': product
    })


@login_required(login_url='vendor_login')
def vendor_delete_product(request, product_id):
    """Vendor delete product view"""
    if request.user.role != 'vendor':
        return redirect('dashboard')
    
    try:
        vendor_profile = request.user.vendor_profile
    except VendorProfile.DoesNotExist:
        return redirect('dashboard')
    
    product = get_object_or_404(Product, id=product_id, vendor=vendor_profile)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" deleted successfully!')
        return redirect('vendor_products')
    
    return render(request, 'accounts/vendor_confirm_delete.html', {'product': product})


# ============================================================================
# CUSTOMER PRODUCT BROWSING VIEWS
# ============================================================================

def products_list(request):
    """Customer product listing view with search and filters"""
    # Get only approved products
    products = Product.objects.filter(approval_status='approved').order_by('-created_at')
    
    # Search functionality
    search_query = request.GET.get('q', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Price filter
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    
    if min_price:
        try:
            products = products.filter(price__gte=Decimal(min_price))
        except:
            pass
    
    if max_price:
        try:
            products = products.filter(price__lte=Decimal(max_price))
        except:
            pass
    
    # Category filter (if you add category field later)
    # category = request.GET.get('category')
    # if category:
    #     products = products.filter(category=category)
    
    context = {
        'products': products,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
    }
    return render(request, 'accounts/products_list.html', context)


def product_detail(request, product_id):
    """Product detail view"""
    product = get_object_or_404(Product, id=product_id, approval_status='approved')
    
    if request.method == 'POST' and request.user.is_authenticated:
        # Add to cart
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity > product.stock:
            messages.error(request, f'Only {product.stock} items available in stock.')
        elif quantity < 1:
            messages.error(request, 'Quantity must be at least 1.')
        else:
            # Get or create cart
            cart, created = Cart.objects.get_or_create(user=request.user)
            
            # Add or update cart item
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={'quantity': quantity}
            )
            
            if not created:
                cart_item.quantity += quantity
                if cart_item.quantity > product.stock:
                    cart_item.quantity = product.stock
                    messages.warning(request, f'Cart updated to max available stock: {product.stock} items.')
                cart_item.save()
            
            messages.success(request, f'Added {quantity} {product.name}(s) to cart!')
            return redirect('cart')
    
    context = {
        'product': product
    }
    return render(request, 'accounts/product_detail.html', context)


# ============================================================================
# SHOPPING CART VIEWS
# ============================================================================

@login_required(login_url='customer_login')
def cart(request):
    """Shopping cart view"""
    if request.user.role != 'customer':
        return redirect('dashboard')
    
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.cartitem_set.all()
    
    context = {
        'cart': cart,
        'cart_items': cart_items
    }
    return render(request, 'accounts/cart.html', context)


@login_required(login_url='customer_login')
@require_http_methods(["POST"])
def add_to_cart(request, product_id):
    """Add product to cart (AJAX)"""
    if request.user.role != 'customer':
        return JsonResponse({'error': 'Only customers can add to cart'}, status=403)
    
    product = get_object_or_404(Product, id=product_id, approval_status='approved')
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity < 1 or quantity > product.stock:
        return JsonResponse({'error': f'Invalid quantity. Max stock: {product.stock}'}, status=400)
    
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        cart_item.quantity += quantity
        if cart_item.quantity > product.stock:
            cart_item.quantity = product.stock
        cart_item.save()
    
    return JsonResponse({
        'success': True,
        'message': f'Added to cart!',
        'total_items': cart.total_items,
        'total_price': str(cart.total_price)
    })


@login_required(login_url='customer_login')
@require_http_methods(["POST"])
def update_cart_item(request, cart_item_id):
    """Update cart item quantity"""
    if request.user.role != 'customer':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart__user=request.user)
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity < 1 or quantity > cart_item.product.stock:
        return JsonResponse({
            'error': f'Invalid quantity. Max stock: {cart_item.product.stock}'
        }, status=400)
    
    cart_item.quantity = quantity
    cart_item.save()
    
    cart = cart_item.cart
    return JsonResponse({
        'success': True,
        'total_items': cart.total_items,
        'total_price': str(cart.total_price),
        'item_total': str(cart_item.get_total_price())
    })


@login_required(login_url='customer_login')
@require_http_methods(["POST"])
def remove_from_cart(request, cart_item_id):
    """Remove item from cart"""
    if request.user.role != 'customer':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart__user=request.user)
    cart = cart_item.cart
    product_name = cart_item.product.name
    
    cart_item.delete()
    
    return JsonResponse({
        'success': True,
        'message': f'Removed from cart',
        'total_items': cart.total_items,
        'total_price': str(cart.total_price)
    })


# ============================================================================
# CHECKOUT & PAYMENT VIEWS
# ============================================================================

@login_required(login_url='customer_login')
def checkout(request):
    """Checkout view with shipping form"""
    if request.user.role != 'customer':
        return redirect('dashboard')
    
    cart = Cart.objects.filter(user=request.user).first()
    if not cart or cart.cartitem_set.count() == 0:
        messages.error(request, 'Your cart is empty.')
        return redirect('products_list')
    
    if request.method == 'POST':
        form = OrderCheckoutForm(request.POST)
        if form.is_valid():
            # Create order
            order = Order.objects.create(
                user=request.user,
                total_amount=cart.total_price,
                status='pending',
                shipping_name=form.cleaned_data['shipping_name'],
                shipping_email=form.cleaned_data['shipping_email'],
                shipping_phone=form.cleaned_data['shipping_phone'],
                shipping_address=form.cleaned_data['shipping_address'],
                shipping_city=form.cleaned_data['shipping_city'],
                shipping_postal_code=form.cleaned_data['shipping_postal_code']
            )
            
            # Create order items
            for cart_item in cart.cartitem_set.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    price=cart_item.product.price
                )
            
            # Store order ID in session for payment
            request.session['order_id'] = str(order.id)
            request.session['order_total'] = str(cart.total_price)
            
            messages.success(request, 'Order created! Proceeding to payment...')
            return redirect('payment')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = OrderCheckoutForm()
    
    context = {
        'form': form,
        'cart': cart
    }
    return render(request, 'accounts/checkout.html', context)


@login_required(login_url='customer_login')
def payment(request):
    """Razorpay payment view"""
    if request.user.role != 'customer':
        return redirect('dashboard')
    
    order_id = request.session.get('order_id')
    if not order_id:
        messages.error(request, 'No order found.')
        return redirect('products_list')
    
    try:
        order = Order.objects.get(id=order_id, user=request.user)
    except Order.DoesNotExist:
        messages.error(request, 'Order not found.')
        return redirect('products_list')
    
    # Initialize Razorpay client
    razorpay_key_id = os.environ.get('RAZORPAY_KEY_ID')
    razorpay_key_secret = os.environ.get('RAZORPAY_KEY_SECRET')
    
    if not razorpay_key_id or not razorpay_key_secret:
        messages.error(request, 'Payment gateway not configured. Please contact support.')
        return redirect('order_summary', order_id=order_id)
    
    client = razorpay.Client(auth=(razorpay_key_id, razorpay_key_secret))
    
    # Create Razorpay order
    razorpay_order = client.order.create({
        'amount': int(order.total_amount * 100),  # Convert to paise
        'currency': 'INR',
        'payment_capture': '1'
    })
    
    order.razorpay_order_id = razorpay_order['id']
    order.save()
    
    context = {
        'order': order,
        'razorpay_order_id': razorpay_order['id'],
        'razorpay_key_id': razorpay_key_id,
        'amount': int(order.total_amount * 100)
    }
    return render(request, 'accounts/payment.html', context)


@login_required(login_url='customer_login')
def payment_callback(request):
    """Razorpay payment callback"""
    if request.user.role != 'customer':
        return redirect('dashboard')
    
    payment_id = request.POST.get('razorpay_payment_id')
    razorpay_order_id = request.POST.get('razorpay_order_id')
    signature = request.POST.get('razorpay_signature')
    
    razorpay_key_secret = os.environ.get('RAZORPAY_KEY_SECRET')
    
    if not razorpay_key_secret:
        messages.error(request, 'Payment verification failed.')
        return redirect('cart')
    
    # Verify signature
    import hmac
    import hashlib
    
    data = f'{razorpay_order_id}|{payment_id}'
    expected_signature = hmac.new(
        razorpay_key_secret.encode(),
        data.encode(),
        hashlib.sha256
    ).hexdigest()
    
    if expected_signature == signature:
        # Payment successful
        try:
            order = Order.objects.get(
                razorpay_order_id=razorpay_order_id,
                user=request.user
            )
            order.status = 'paid'
            order.payment_id = payment_id
            order.save()
            
            # Update product stock
            for order_item in order.orderitem_set.all():
                product = order_item.product
                product.stock -= order_item.quantity
                product.save()
            
            # Clear cart
            cart = Cart.objects.filter(user=request.user).first()
            if cart:
                cart.cartitem_set.all().delete()
            
            # Clear session
            if 'order_id' in request.session:
                del request.session['order_id']
            if 'order_total' in request.session:
                del request.session['order_total']
            
            messages.success(request, 'Payment successful! Your order is confirmed.')
            return redirect('order_summary', order_id=order.id)
        except Order.DoesNotExist:
            messages.error(request, 'Order not found.')
            return redirect('cart')
    else:
        messages.error(request, 'Payment verification failed. Please contact support.')
        return redirect('cart')


# ============================================================================
# ORDER TRACKING VIEWS
# ============================================================================

@login_required(login_url='customer_login')
def order_summary(request, order_id):
    """Order summary and confirmation page"""
    if request.user.role != 'customer':
        return redirect('dashboard')
    
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = order.orderitem_set.all()
    
    context = {
        'order': order,
        'order_items': order_items
    }
    return render(request, 'accounts/order_summary.html', context)


@login_required(login_url='customer_login')
def orders_history(request):
    """Customer order history"""
    if request.user.role != 'customer':
        return redirect('dashboard')
    
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'orders': orders
    }
    return render(request, 'accounts/orders_history.html', context)

