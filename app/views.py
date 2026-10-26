from django.shortcuts import render,redirect


# Create your views here.
from app.models import *
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

from django.contrib.auth import authenticate, login
from django.contrib import messages


def login_user(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if not request.POST.get('remember'):
                request.session.set_expiry(0)
            return redirect('home')
    return render(request, 'login.html')


@login_required(login_url='login')
def home(request):
    restaurants=Restaurant.objects.all()
    return render(request,'home.html',{'restaurants': restaurants})


@login_required(login_url='login')
def restaurants(request):
    restaurants=Restaurant.objects.all()

    search=request.GET.get('search')
    if search:
        restaurants=Restaurant.objects.filter(name__icontains=search)
    else:
        restaurants=Restaurant.objects.all()

    return render(request,'restaurants.html',{'restaurants': restaurants})


def menu(request, id):
    foods=FoodItem.objects.filter(restaurant_id=id)

    return render(request,'menu.html',{'foods': foods})


def add_to_cart(request, id):
    food=FoodItem.objects.get(id=id)

    Cart.objects.create(food=food,quantity=1)
    return redirect('cart')

@login_required(login_url='login')
def cart(request):
    cart_items=Cart.objects.all()

    total=0

    for item in cart_items:
        total+=item.food.price * item.quantity

    return render(request,'cart.html',{'cart_items': cart_items,'total': total})

def remove_cart(request,id):

    item = Cart.objects.get(id=id)

    item.delete()
    return redirect('cart')


def place_order(request):
    cart_items = Cart.objects.all()

    total = 0

    for item in cart_items:
        total+=item.food.price * item.quantity

    order = Order.objects.create(total_amount=total,status='Pending')
    cart_items.delete()
    return redirect('tracker', order.id)



def tracker(request,id):
    order=Order.objects.get(id=id)
    
    d={'order':order}
    return render(request,'tracker.html',d)

@login_required(login_url='login')
def logout_user(request):

    logout(request)
    return redirect('login')

def register(request):

    if request.method=="POST":
        username=request.POST['username']
        email=request.POST['email']
        password=request.POST['password']
        User.objects.create_user(username=username,email=email,password=password)
        return redirect('login')
    return render(request,'register.html')



def forgot_password(request):
    if request.method == "POST":
        username = request.POST.get("username")
        new_password = request.POST.get("new_password")
        try:
            user = User.objects.get(username=username)
            user.set_password(new_password)
            user.save()
            messages.success(request, "Password changed successfully.")
            return redirect("login")

        except User.DoesNotExist:
            messages.error(request, "Username not found.")
    return render(request, "forgot_password.html")