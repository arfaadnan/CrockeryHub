from django.shortcuts import render, get_object_or_404, redirect

from django.http import FileResponse

from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm

from django.db.models import Sum

import io

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

from .models import (
    Product,
    Order,
    OrderItem,
    Review,
    Coupon,
    Contact,
    Newsletter,
)



from .forms import RegisterForm, ReviewForm, ProfileForm

from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash



def home(request):

    featured_products = Product.objects.filter(featured=True)[:8]

    latest_products = Product.objects.order_by("-id")[:8]

    best_sellers = Product.objects.order_by("-stock")[:4]

    categories = Product.CATEGORY_CHOICES

    return render(
        request,
        "products/home.html",
        {
            "featured_products": featured_products,
            "latest_products": latest_products,
            "best_sellers": best_sellers,
            "categories": categories,
        },
    )


def products(request):

    query = request.GET.get("q")

    category = request.GET.get("category")

    sort = request.GET.get("sort")

    featured = request.GET.get("featured")

    products = Product.objects.all()

    if query:

        products = products.filter(
            name__icontains=query
        )

    if category:

        products = products.filter(
            category=category
        )

    if featured:

        products = products.filter(
            featured=True
        )

    if sort == "low":

        products = products.order_by("price")

    elif sort == "high":

        products = products.order_by("-price")

    categories = Product.CATEGORY_CHOICES

    return render(
        request,
        "products/products.html",
        {
            "products": products,
            "query": query,
            "category": category,
            "categories": categories,
            "sort": sort,
            "featured": featured,
        },
    )


def product_detail(request, id):

    product = get_object_or_404(Product, id=id)

    # Recently Viewed Products
    recent = request.session.get("recent", [])

    if product.id in recent:
        recent.remove(product.id)

    recent.insert(0, product.id)
    request.session["recent"] = recent[:6]

    # Review Form
    if request.method == "POST":

        if not request.user.is_authenticated:
            return redirect("login")

        form = ReviewForm(request.POST)

        if form.is_valid():

            review = form.save(commit=False)

            review.product = product
            review.user = request.user

            review.save()

            return redirect("product_detail", id=product.id)

    else:

        form = ReviewForm()

    # Related Products
    related_products = Product.objects.filter(
        category=product.category
    ).exclude(id=product.id)[:4]

    # Recently Viewed Products
    recent_products = Product.objects.filter(
        id__in=request.session.get("recent", [])
    ).exclude(id=product.id)

    # Frequently Bought Together
    recommended_products = product.recommended_products.all()

    # Reviews
    reviews = product.reviews.all().order_by("-created_at")

    average_rating = 0

    if reviews.exists():

        total = sum(review.rating for review in reviews)

        average_rating = round(total / reviews.count(), 1)

    return render(
        request,
        "products/detail.html",
        {
            "product": product,
            "related_products": related_products,
            "recent_products": recent_products,
            "recommended_products": recommended_products,
            "form": form,
            "reviews": reviews,
            "average_rating": average_rating,
        },
    )

def add_to_cart(request, id):

    product = get_object_or_404(Product, id=id)

    cart = request.session.get("cart", {})

    pid = str(id)

    current_quantity = cart.get(pid, 0)

    if current_quantity < product.stock:
        cart[pid] = current_quantity + 1

    request.session["cart"] = cart

    return redirect("cart")
def cart(request):
    cart=request.session.get("cart",{})
    cart_products=[]; total=0
    for pid,qty in cart.items():
        product=get_object_or_404(Product,id=pid)
        subtotal=product.price*qty
        total+=subtotal
        cart_products.append({"product":product,"quantity":qty,"subtotal":subtotal})
    return render(request,"products/cart.html",{"cart_products":cart_products,"total":total})

def increase_quantity(request, id):

    product = get_object_or_404(Product, id=id)

    cart = request.session.get("cart", {})

    pid = str(id)

    if pid in cart:

        if cart[pid] < product.stock:

            cart[pid] += 1

    request.session["cart"] = cart

    return redirect("cart")
def decrease_quantity(request,id):
    cart=request.session.get("cart",{})
    pid=str(id)
    if pid in cart:
        cart[pid]-=1
        if cart[pid]<=0: del cart[pid]
    request.session["cart"]=cart
    return redirect("cart")

def remove_from_cart(request,id):
    cart=request.session.get("cart",{})
    cart.pop(str(id),None)
    request.session["cart"]=cart
    return redirect("cart")

def checkout(request):

    cart = request.session.get("cart", {})

    if not cart:
        return redirect("cart")

    total = 0

    for pid, qty in cart.items():
        product = get_object_or_404(Product, id=pid)
        total += product.price * qty

    discount = 0

    if request.method == "POST":

        coupon_code = request.POST.get("coupon")

        if coupon_code:

            try:

                coupon = Coupon.objects.get(
                    code=coupon_code,
                    active=True
                )

                discount = (total * coupon.discount) / 100
                total = total - discount

            except Coupon.DoesNotExist:

                return render(
                    request,
                    "products/checkout.html",
                    {
                        "total": total,
                        "error": "❌ Invalid Coupon Code!"
                    }
                )

        order = Order.objects.create(

            customer=request.user if request.user.is_authenticated else None,

            customer_name=request.POST.get("customer_name"),

            phone=request.POST.get("phone"),

            address=request.POST.get("address"),

            city=request.POST.get("city"),

            total_amount=total,

        )

        for pid, qty in cart.items():

            product = get_object_or_404(Product, id=pid)

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=qty,
                price=product.price,
            )

            product.stock -= qty
            product.save()

        request.session["cart"] = {}

        return render(
            request,
            "products/order_success.html",
            {
                "order": order,
                "customer_name": order.customer_name,
                "total": total,
                "discount": discount,
            }
        )

    return render(
        request,
        "products/checkout.html",
        {
            "total": total,
        }
    )


def wishlist(request):
    wishlist=request.session.get("wishlist",[])
    products=Product.objects.filter(id__in=wishlist)
    return render(request,"products/wishlist.html",{"products":products})

def add_to_wishlist(request,id):
    wishlist=request.session.get("wishlist",[])
    pid=str(id)
    if pid not in wishlist:
        wishlist.append(pid)
    request.session["wishlist"]=wishlist
    return redirect("wishlist")
def register(request):

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            return redirect("home")

    else:

        form = RegisterForm()

    return render(
        request,
        "products/register.html",
        {
            "form": form
        }
    )
def user_login(request):

    if request.method == "POST":

        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():

            user = form.get_user()

            login(request, user)

            return redirect("home")

    else:

        form = AuthenticationForm()

    return render(
        request,
        "products/login.html",
        {
            "form": form
        }
    )


def user_logout(request):

    logout(request)

    return redirect("home")
def cart_count(request):

    cart = request.session.get("cart", {})

    total_items = sum(cart.values())

    return {
        "cart_count": total_items
    }
    
def register(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            return redirect("home")

    else:

        form = RegisterForm()

    return render(
        request,
        "products/register.html",
        {
            "form": form
        }
    )


def user_login(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            username = form.cleaned_data.get("username")

            password = form.cleaned_data.get("password")

            user = authenticate(
                username=username,
                password=password
            )

            if user:

                login(request, user)

                return redirect("home")

    else:

        form = AuthenticationForm()

    return render(
        request,
        "products/login.html",
        {
            "form": form
        }
    )


def user_logout(request):

    logout(request)

    return redirect("home")    


@login_required
def my_orders(request):

    orders = Order.objects.filter(
        customer=request.user
    ).order_by("-created_at")

    return render(
        request,
        "products/my_orders.html",
        {
            "orders": orders
        }
    )
    
  

@login_required
def order_detail(request, id):

    order = get_object_or_404(
        Order,
        id=id,
        customer=request.user
    )

    return render(
        request,
        "products/order_detail.html",
        {
            "order": order
        }
    )  
    
    
def download_invoice(request, id):

    order = get_object_or_404(Order, id=id)

    buffer = io.BytesIO()

    pdf = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph("<b>CrockeryHub Invoice</b>", styles["Title"])
    )

    elements.append(
        Paragraph(f"Order ID : {order.id}", styles["Normal"])
    )

    elements.append(
        Paragraph(f"Customer : {order.customer_name}", styles["Normal"])
    )

    elements.append(
        Paragraph(f"Phone : {order.phone}", styles["Normal"])
    )

    elements.append(
        Paragraph(f"City : {order.city}", styles["Normal"])
    )

    elements.append(
        Paragraph(f"Status : {order.status}", styles["Normal"])
    )

    elements.append(
        Paragraph("<br/>", styles["Normal"])
    )

    data = [

        ["Product", "Qty", "Price"]

    ]

    for item in order.items.all():

        data.append([

            item.product.name,

            str(item.quantity),

            f"Rs. {item.price}"

        ])

    data.append([

        "",

        "Total",

        f"Rs. {order.total_amount}"

    ])

    table = Table(data)

    table.setStyle(

        TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),

            ("GRID", (0, 0), (-1, -1), 1, colors.black),

            ("BACKGROUND", (0, 1), (-1, -1), colors.beige),

            ("BOTTOMPADDING", (0, 0), (-1, 0), 10),

        ])

    )

    elements.append(table)

    pdf.build(elements)

    buffer.seek(0)

    return FileResponse(
        buffer,
        as_attachment=True,
        filename=f"Invoice_{order.id}.pdf"
    )    
   
@login_required
def admin_dashboard(request):

    total_products = Product.objects.count()

    total_orders = Order.objects.count()

    total_reviews = Review.objects.count()

    total_sales = Order.objects.aggregate(
        total=Sum("total_amount")
    )["total"] or 0

    latest_orders = Order.objects.order_by("-created_at")[:5]

    context = {
        "total_products": total_products,
        "total_orders": total_orders,
        "total_reviews": total_reviews,
        "total_sales": total_sales,
        "latest_orders": latest_orders,
    }

    return render(
        request,
        "products/admin_dashboard.html",
        context,
    )    
    
def contact(request):

    if request.method == "POST":

        Contact.objects.create(
            name=request.POST.get("name"),
            email=request.POST.get("email"),
            subject=request.POST.get("subject"),
            message=request.POST.get("message"),
        )

        return render(
            request,
            "products/contact_success.html"
        )

    return render(
        request,
        "products/contact.html"
    )    
    
def subscribe(request):

    if request.method == "POST":

        email = request.POST.get("email")

        if email:

            Newsletter.objects.get_or_create(email=email)

        return redirect("home")

    return redirect("home")    


@login_required
def profile(request):

    if request.method == "POST":

        form = ProfileForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():

            form.save()

            return redirect("profile")

    else:

        form = ProfileForm(instance=request.user)

    return render(
        request,
        "products/profile.html",
        {
            "form": form,
        },
    )
    
@login_required
def change_password(request):

    if request.method == "POST":

        form = PasswordChangeForm(
            request.user,
            request.POST
        )

        if form.is_valid():

            user = form.save()

            update_session_auth_hash(
                request,
                user
            )

            return redirect("profile")

    else:

        form = PasswordChangeForm(request.user)

    return render(
        request,
        "products/change_password.html",
        {
            "form": form
        }
    )    