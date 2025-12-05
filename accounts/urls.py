from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Customer URLs
    path('customer/register/', views.customer_register, name='customer_register'),
    path('customer/login/', views.customer_login, name='customer_login'),
    path('customer/dashboard/', views.customer_dashboard, name='customer_dashboard'),
    
    # Vendor URLs
    path('vendor/register/', views.vendor_register, name='vendor_register'),
    path('vendor/login/', views.vendor_login, name='vendor_login'),
    path('vendor/dashboard/', views.vendor_dashboard, name='vendor_dashboard'),
    path('vendor/pending/', views.vendor_pending, name='vendor_pending'),
    path('vendor/pending-registration/', views.vendor_pending_after_registration, name='vendor_pending_after_registration'),
    
    # Vendor Product Management
    path('vendor/products/add/', views.vendor_add_product, name='vendor_add_product'),
    path('vendor/products/', views.vendor_products, name='vendor_products'),
    path('vendor/products/<uuid:product_id>/edit/', views.vendor_edit_product, name='vendor_edit_product'),
    path('vendor/products/<uuid:product_id>/delete/', views.vendor_delete_product, name='vendor_delete_product'),
    
    # Customer Shopping
    path('products/', views.products_list, name='products_list'),
    path('products/<uuid:product_id>/', views.product_detail, name='product_detail'),
    
    # Shopping Cart
    path('cart/', views.cart, name='cart'),
    path('cart/add/<uuid:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<uuid:cart_item_id>/', views.update_cart_item, name='update_cart_item'),
    path('cart/remove/<uuid:cart_item_id>/', views.remove_from_cart, name='remove_from_cart'),
    
    # Checkout & Payment
    path('checkout/', views.checkout, name='checkout'),
    path('payment/', views.payment, name='payment'),
    path('payment/callback/', views.payment_callback, name='payment_callback'),
    
    # Order Tracking
    path('orders/<uuid:order_id>/', views.order_summary, name='order_summary'),
    path('orders/', views.orders_history, name='orders_history'),
    
    # Logout
    path('logout/', views.logout_view, name='logout'),
]
