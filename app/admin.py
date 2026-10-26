from django.contrib import admin

# Register your models here.

from app.models import *

admin.site.register(Restaurant)
admin.site.register(FoodItem)
admin.site.register(Cart)
admin.site.register(Order)