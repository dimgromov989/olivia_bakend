from .models import Cart, CartItem

GUEST_CART_COOKIE = "guest_cart_id"
GUEST_CART_COOKIE_MAX_AGE = 60 * 60 * 24 * 30


def merge_guest_cart_into_user_cart(user, guest_id):
    if not guest_id:
        return

    guest_cart = Cart.objects.filter(session_id=guest_id, user=None).first()
    if not guest_cart:
        return

    user_cart = Cart.objects.filter(user=user).first()
    if not user_cart:
        user_cart = Cart.objects.create(user=user)

    for item in guest_cart.items.select_related("product"):
        cart_item, _ = CartItem.objects.get_or_create(
            cart=user_cart,
            product=item.product,
            defaults={"quantity": 0},
        )
        cart_item.quantity += item.quantity
        cart_item.save()

    guest_cart.delete()


def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if not cart:
            cart = Cart.objects.create(user=request.user)

        guest_id = request.COOKIES.get(GUEST_CART_COOKIE)
        if guest_id:
            merge_guest_cart_into_user_cart(request.user, guest_id)

        return cart

    guest_id = request.COOKIES.get(GUEST_CART_COOKIE)
    if guest_id:
        try:
            return Cart.objects.get(session_id=guest_id, user=None)
        except (Cart.DoesNotExist, ValueError):
            pass

    return Cart.objects.create(user=None)


def set_guest_cart_cookie(response, request, cart):
    if request.user.is_authenticated:
        response.delete_cookie(GUEST_CART_COOKIE)
        return response

    if cart.session_id:
        response.set_cookie(
            GUEST_CART_COOKIE,
            str(cart.session_id),
            max_age=GUEST_CART_COOKIE_MAX_AGE,
            httponly=True,
            samesite="Lax",
        )
    return response
