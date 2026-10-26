"""
URL configuration for projectfood project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from app.views import *

from django.conf.urls.static import static
from django.conf import settings


urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/',login_user,name='login'),
    path('home/',home,name='home'),
    path('restaurants/',restaurants,name='restaurants'),
    path('menu/<int:id>/',menu,name='menu'),
    path('add-to-cart/<int:id>/',add_to_cart,name='add_to_cart'),
    path('cart/',cart,name='cart'),
    path('remove_cart/<int:id>/',remove_cart,name='remove_cart'),
    path('place_order/',place_order,name='place_order'),
    path('tracker/<int:id>/',tracker,name='tracker'),
    path('logout/',logout_user,name='logout'),
    path('register/',register, name='register'), 
    path('forgot_password/',forgot_password, name='forgot_password'),  
]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )

