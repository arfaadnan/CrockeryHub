from .views import cart_count

def cart_count(request):

    cart = request.session.get("cart", {})

    total_items = sum(cart.values())

    wishlist = request.session.get("wishlist", [])

    return {

        "cart_count": total_items,

        "wishlist_count": len(wishlist),

    }