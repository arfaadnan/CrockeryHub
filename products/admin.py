from django.contrib import admin
from .models import Product, Order, OrderItem, Review

from .models import Product, Order, OrderItem, Review, Coupon, Contact, Newsletter

from .models import ProductImage


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    inlines = [ProductImageInline]

    list_display = (
        "name",
        "category",
        "price",
        "stock",
        "stock_status",
        "featured",
    )

    list_filter = (
        "category",
        "featured",
    )

    search_fields = (
        "name",
        "description",
    )

    list_editable = (
        "price",
        "stock",
        "featured",
    )

    filter_horizontal = (
        "recommended_products",
    )

    @admin.display(description="Stock Status")
    def stock_status(self, obj):

        if obj.stock == 0:
            return "❌ Out of Stock"

        elif obj.stock <= 5:
            return "⚠️ Low Stock"

        return "✅ In Stock"

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "customer_name",
        "phone",
        "city",
        "status",
        "total_amount",
        "created_at",
    )

    list_filter = (
        "status",
        "city",
        "created_at",
    )

    search_fields = (
        "customer_name",
        "phone",
        "city",
    )

    list_editable = (
        "status",
    )

    ordering = (
        "-created_at",
    )

    inlines = [
        OrderItemInline,
    ]


@admin.register(Review)

class ReviewAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "product", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("user__username", "product__name")    
@admin.register(Coupon)


class CouponAdmin(admin.ModelAdmin):

    list_display = (
        "code",
        "discount",
        "active",
        "created_at",
    )

    list_editable = (
        "discount",
        "active",
    )

    search_fields = (
        "code",
    )    
    
@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "email",
        "subject",
        "created_at",
    )

    search_fields = (
        "name",
        "email",
        "subject",
    )

    ordering = (
        "-created_at",
    )    
    
    
@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):

    list_display = (
        "email",
        "created_at",
    )

    search_fields = (
        "email",
    )

    ordering = (
        "-created_at",
    )    
    