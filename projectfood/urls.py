
from django.contrib import admin
from django.urls import path
from django.shortcuts import redirect
from app.views import *

from django.conf.urls.static import static
from django.conf import settings


urlpatterns = [
    path('admin/', admin.site.urls),

    # Homepage
    path('', home, name='home'),

    # Keep the old /home/ URL working
    path('home/', lambda request: redirect('home')),

    path('login/', login_user, name='login'),
    path('restaurants/', restaurants, name='restaurants'),
    path('menu/<int:id>/', menu, name='menu'),
    path('add-to-cart/<int:id>/', add_to_cart, name='add_to_cart'),
    path('cart/', cart, name='cart'),
    path('remove_cart/<int:id>/', remove_cart, name='remove_cart'),
    path('place_order/', place_order, name='place_order'),
    path('tracker/<int:id>/', tracker, name='tracker'),
    path('logout/', logout_user, name='logout'),
    path('register/', register, name='register'),
    path('forgot_password/', forgot_password, name='forgot_password'),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
