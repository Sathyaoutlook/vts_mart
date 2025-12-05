from django.contrib import admin
from django.utils.html import format_html
from .models import User, VendorProfile, Product, Cart, Order, OrderItem, CartItem


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'get_role_badge', 'first_name', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'created_at']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('username', 'email', 'first_name', 'last_name', 'phone')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Role', {
            'fields': ('role',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_role_badge(self, obj):
        colors = {
            'customer': '#2196F3',
            'vendor': '#673AB7',
        }
        color = colors.get(obj.role, '#999')
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            color,
            obj.get_role_display()
        )
    get_role_badge.short_description = 'Role'


@admin.register(VendorProfile)
class VendorProfileAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'user', 'get_status_badge', 'business_type', 'city', 'created_at']
    list_filter = ['approval_status', 'created_at', 'city']
    search_fields = ['company_name', 'user__username', 'user__email', 'tax_id']
    readonly_fields = ['created_at', 'updated_at', 'approved_at']
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Company Information', {
            'fields': ('company_name', 'business_type', 'tax_id')
        }),
        ('Contact', {
            'fields': ('phone',)
        }),
        ('Address', {
            'fields': ('address', 'city', 'state', 'postal_code')
        }),
        ('Approval', {
            'fields': ('approval_status', 'approved_at'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_status_badge(self, obj):
        colors = {
            'pending': '#FFB74D',
            'approved': '#4CAF50',
            'rejected': '#f44336',
        }
        color = colors.get(obj.approval_status, '#999')
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            color,
            obj.get_approval_status_display()
        )
    get_status_badge.short_description = 'Status'
    
    actions = ['approve_vendors', 'reject_vendors']
    
    def approve_vendors(self, request, queryset):
        from django.utils import timezone
        count = 0
        for vendor in queryset.filter(approval_status='pending'):
            vendor.approval_status = 'approved'
            vendor.approved_at = timezone.now()
            vendor.save()
            count += 1
        self.message_user(request, f'{count} vendor(s) have been approved.')
    approve_vendors.short_description = 'Approve selected vendors'
    
    def reject_vendors(self, request, queryset):
        count = queryset.filter(approval_status='pending').update(approval_status='rejected')
        self.message_user(request, f'{count} vendor(s) have been rejected.')
    reject_vendors.short_description = 'Reject selected vendors'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'vendor', 'get_formatted_price', 'stock', 'get_status_badge', 'created_at']
    list_filter = ['approval_status', 'created_at', 'vendor', 'category']
    search_fields = ['name', 'description', 'vendor__company_name']
    readonly_fields = ['created_at', 'updated_at', 'approved_at']
    fieldsets = (
        ('Product Information', {
            'fields': ('vendor', 'name', 'description', 'category')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'stock')
        }),
        ('Image', {
            'fields': ('image',)
        }),
        ('Approval', {
            'fields': ('approval_status', 'approved_at'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_formatted_price(self, obj):
        return f"₹{obj.price:,.2f}"
    get_formatted_price.short_description = 'Price'
    
    def get_status_badge(self, obj):
        colors = {
            'pending': '#FFB74D',
            'approved': '#4CAF50',
            'rejected': '#f44336',
        }
        color = colors.get(obj.approval_status, '#999')
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            color,
            obj.get_approval_status_display()
        )
    get_status_badge.short_description = 'Status'
    
    actions = ['approve_products', 'reject_products']
    
    def approve_products(self, request, queryset):
        from django.utils import timezone
        count = 0
        for product in queryset.filter(approval_status='pending'):
            product.approval_status = 'approved'
            product.approved_at = timezone.now()
            product.save()
            count += 1
        self.message_user(request, f'{count} product(s) have been approved.')
    approve_products.short_description = 'Approve selected products'
    
    def reject_products(self, request, queryset):
        count = queryset.filter(approval_status='pending').update(approval_status='rejected')
        self.message_user(request, f'{count} product(s) have been rejected.')
    reject_products.short_description = 'Reject selected products'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'price']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'customer', 'get_formatted_total', 'get_status_badge', 'created_at']
    list_filter = ['status', 'created_at', 'payment_method']
    search_fields = ['order_number', 'customer__username', 'customer__email']
    readonly_fields = ['created_at', 'updated_at', 'order_number', 'payment_id']
    inlines = [OrderItemInline]
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'customer', 'payment_id', 'payment_method')
        }),
        ('Amount', {
            'fields': ('total_amount',)
        }),
        ('Shipping Details', {
            'fields': ('shipping_name', 'shipping_email', 'shipping_phone', 'shipping_address', 'shipping_city', 'shipping_postal_code')
        }),
        ('Status', {
            'fields': ('status', 'delivered_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_formatted_total(self, obj):
        return f"₹{obj.total_amount:,.2f}"
    get_formatted_total.short_description = 'Total Amount'
    
    def get_status_badge(self, obj):
        colors = {
            'pending': '#FFB74D',
            'paid': '#2196F3',
            'processing': '#673AB7',
            'shipped': '#00BCD4',
            'delivered': '#4CAF50',
            'cancelled': '#f44336',
        }
        color = colors.get(obj.status, '#999')
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            color,
            obj.get_status_display()
        )
    get_status_badge.short_description = 'Status'