from django.urls import path
from . import views

urlpatterns = [

    path("", views.home, name="home"),

    path("products/", views.products, name="products"),

    path("product/<int:id>/", views.product_detail, name="product_detail"),

    path("cart/", views.cart, name="cart"),

    path("cart/add/<int:id>/", views.add_to_cart, name="add_to_cart"),

    path("cart/increase/<int:id>/", views.increase_quantity, name="increase_quantity"),

    path("cart/decrease/<int:id>/", views.decrease_quantity, name="decrease_quantity"),

    path("cart/remove/<int:id>/", views.remove_from_cart, name="remove_from_cart"),

    path("checkout/", views.checkout, name="checkout"),

    path("wishlist/", views.wishlist, name="wishlist"),

    path("wishlist/add/<int:id>/", views.add_to_wishlist, name="add_to_wishlist"),

    path("register/", views.register, name="register"),
    
    path("login/", views.user_login, name="login"),

    path("logout/", views.user_logout, name="logout"),
    
    path("my-orders/", views.my_orders, name="my_orders"),
    
    path("my-orders/<int:id>/", views.order_detail, name="order_detail"),
    
    path("invoice/<int:id>/", views.download_invoice, name="download_invoice"),
    
    path("dashboard/", views.admin_dashboard, name="admin_dashboard"),
    
    path("contact/", views.contact, name="contact"),
    
    path("subscribe/", views.subscribe, name="subscribe"),
    
    path("profile/", views.profile, name="profile"),
    
    path("change-password/",views.change_password, name="change_password"),
]