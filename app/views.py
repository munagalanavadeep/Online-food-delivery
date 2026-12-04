
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings

from app.models import Restaurant, FoodItem, Cart, Order


# LOGIN
def login_user(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            if not request.POST.get('remember'):
                request.session.set_expiry(0)

            return redirect('home')

        messages.error(request, "Invalid username or password.")

    return render(request, 'login.html')


# HOME
@login_required(login_url='login')
def home(request):
    restaurants = Restaurant.objects.all()

    return render(
        request,
        'home.html',
        {'restaurants': restaurants}
    )


# RESTAURANTS
@login_required(login_url='login')
def restaurants(request):
    search = request.GET.get('search')

    restaurants_list = Restaurant.objects.all()

    if search:
        restaurants_list = restaurants_list.filter(
            name__icontains=search
        )

    return render(
        request,
        'restaurants.html',
        {'restaurants': restaurants_list}
    )


# MENU
@login_required(login_url='login')
def menu(request, id):
    foods = FoodItem.objects.filter(restaurant_id=id)

    return render(
        request,
        'menu.html',
        {'foods': foods}
    )


# ADD TO CART
@login_required(login_url='login')
def add_to_cart(request, id):
    food = get_object_or_404(FoodItem, id=id)

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        food=food,
        defaults={'quantity': 1}
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    messages.success(
        request,
        "Food added to cart successfully."
    )

    return redirect('cart')


# CART
@login_required(login_url='login')
def cart(request):
    cart_items = Cart.objects.filter(user=request.user)

    total = sum(
        item.food.price * item.quantity
        for item in cart_items
    )

    return render(
        request,
        'cart.html',
        {
            'cart_items': cart_items,
            'total': total
        }
    )


# REMOVE CART ITEM
@login_required(login_url='login')
def remove_cart(request, id):
    item = get_object_or_404(
        Cart,
        id=id,
        user=request.user
    )

    item.delete()

    messages.success(
        request,
        "Item removed from cart."
    )

    return redirect('cart')


# PLACE ORDER
@login_required(login_url='login')
def place_order(request):

    # Get only the logged-in customer's cart
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect('cart')

    # Get registered email from the User database
    customer = User.objects.get(id=request.user.id)
    print("========== CUSTOMER DEBUG ==========")
    print("Logged-in username:", request.user.username)
    print("Logged-in user ID:", request.user.id)
    print("Logged-in email:", repr(request.user.email))
    print("Database:", settings.DATABASES['default']['NAME'])
    print("====================================")
    customer_email = customer.email.strip()

    print("CUSTOMER USERNAME:", customer.username)
    print("CUSTOMER EMAIL:", repr(customer_email))
    print("CUSTOMER ID:", customer.id)

    if not customer_email:
        messages.error(
            request,
            "Your account has no registered email. Please register with an email address or update your account."
        )
        return redirect('cart')

    # Calculate total
    total = sum(
        item.food.price * item.quantity
        for item in cart_items
    )

    # Create order linked to customer
    order = Order.objects.create(
        user=customer,
        total_amount=total,
        status='Pending'
    )

    # Send order confirmation email
    try:
        send_mail(
            subject=f"Foodie - Order #{order.id} Confirmed",
            message=f"""
Hello {customer.username},

Your food order has been placed successfully!

Order ID: {order.id}
Total Amount: Rs. {total}
Order Status: Pending

Thank you for choosing Foodie!

Regards,
Foodie Team
""",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer_email],
            fail_silently=False
        )

        messages.success(
            request,
            "Order placed successfully! Confirmation email sent."
        )

    except Exception as e:
        print("ORDER EMAIL ERROR:", repr(e))

        messages.warning(
            request,
            "Order placed successfully, but confirmation email could not be sent."
        )

    # Clear customer's cart
    cart_items.delete()

    return redirect('tracker', id=order.id)


# ORDER TRACKER
@login_required
def tracker(request, id):
    order = get_object_or_404(
        Order.objects.select_related('user'),
        id=id,
        user=request.user
    )

    order.refresh_from_db()

    print("TRACKER ORDER ID:", order.id)
    print("TRACKER STATUS:", repr(order.status))

    response = render(request, 'tracker.html', {'order': order})
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'

    return response
# LOGOUT
@login_required(login_url='login')
def logout_user(request):
    logout(request)

    return redirect('login')


# REGISTER
def register(request):
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password')

        if not username or not email or not password:
            messages.error(
                request,
                "Please fill in all fields."
            )
            return render(request, 'register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, 'register.html')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(
            request,
            "Registration successful. Please login."
        )

        return redirect('login')

    return render(request, 'register.html')


# FORGOT PASSWORD
def forgot_password(request):
    if request.method == "POST":
        username = request.POST.get("username")
        new_password = request.POST.get("new_password")

        try:
            user = User.objects.get(username=username)

            user.set_password(new_password)
            user.save()

            messages.success(
                request,
                "Password changed successfully."
            )

            return redirect("login")

        except User.DoesNotExist:
            messages.error(request, "Username not found.")

    return render(request, "forgot_password.html")
