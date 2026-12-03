
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages

from app.models import Restaurant, FoodItem, Cart, Order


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


@login_required(login_url='login')
def home(request):
    restaurants = Restaurant.objects.all()

    return render(
        request,
        'home.html',
        {'restaurants': restaurants}
    )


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


def menu(request, id):
    foods = FoodItem.objects.filter(restaurant_id=id)

    return render(
        request,
        'menu.html',
        {'foods': foods}
    )


@login_required(login_url='login')
def add_to_cart(request, id):
    food = get_object_or_404(FoodItem, id=id)

    Cart.objects.create(
        food=food,
        quantity=1
    )

    messages.success(request, "Food added to cart successfully.")

    return redirect('cart')


@login_required(login_url='login')
def cart(request):
    cart_items = Cart.objects.all()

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


@login_required(login_url='login')
def remove_cart(request, id):
    item = get_object_or_404(Cart, id=id)

    item.delete()

    messages.success(request, "Item removed from cart.")

    return redirect('cart')


@login_required(login_url='login')
def place_order(request):
    cart_items = Cart.objects.all()

    if not cart_items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect('cart')

    total = sum(
        item.food.price * item.quantity
        for item in cart_items
    )

    order = Order.objects.create(
        total_amount=total,
        status='Pending'
    )

    cart_items.delete()

    return redirect('tracker', id=order.id)


@login_required(login_url='login')
def tracker(request, id):
    order = get_object_or_404(Order, id=id)

    return render(
        request,
        'tracker.html',
        {'order': order}
    )


@login_required(login_url='login')
def logout_user(request):
    logout(request)

    return redirect('login')


def register(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'register.html')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Registration successful. Please login.")

        return redirect('login')

    return render(request, 'register.html')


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
