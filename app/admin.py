
from django.contrib import admin, messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Restaurant, FoodItem, Cart, Order


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'address', 'discount')


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'restaurant', 'price')


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'food', 'quantity')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'total_amount',
        'status',
        'created_at'
    )

    list_filter = ('status', 'created_at')
    readonly_fields = ('created_at',)

    def save_model(self, request, obj, form, change):

        old_status = None

        # Get previous order status
        if change:
            old_order = Order.objects.get(pk=obj.pk)
            old_status = old_order.status

        # Save updated order
        super().save_model(request, obj, form, change)

        print("\n========== ORDER EMAIL DEBUG ==========")
        print("ORDER ID:", obj.id)
        print("OLD STATUS:", old_status)
        print("NEW STATUS:", obj.status)
        print("CUSTOMER:", obj.user)
        print("CUSTOMER EMAIL:", repr(obj.user.email if obj.user else None))

        # Don't send email when status is unchanged
        if not change or old_status == obj.status:
            print("EMAIL SKIPPED: No status change")
            return

        # Email content for each status
        email_templates = {

            'Preparing': (
                f"Order #{obj.id} is Being Prepared",
                f"""
Hello {obj.user.username if obj.user else 'Customer'},

Your food order is now being prepared!

Order ID: {obj.id}
Total Amount: Rs. {obj.total_amount}
Status: Preparing

Thank you for choosing Foodie!
"""
            ),

            'Out for Delivery': (
                f"Order #{obj.id} is Out for Delivery",
                f"""
Hello {obj.user.username if obj.user else 'Customer'},

Your food order is now out for delivery!

Order ID: {obj.id}
Total Amount: Rs. {obj.total_amount}
Status: Out for Delivery

Thank you for choosing Foodie!
"""
            ),

            'Delivered': (
                f"Order #{obj.id} Delivered Successfully",
                f"""
Hello {obj.user.username if obj.user else 'Customer'},

Your food order has been delivered successfully!

Order ID: {obj.id}
Total Amount: Rs. {obj.total_amount}
Status: Delivered

Thank you for choosing Foodie!
"""
            )
        }

        # Find email content
        if obj.status not in email_templates:
            print("EMAIL SKIPPED: No email template for this status")
            return

        subject, message = email_templates[obj.status]

        # Check customer email
        if not obj.user or not obj.user.email:
            print("EMAIL FAILED: Customer email is missing")

            self.message_user(
                request,
                "Order updated, but customer email is missing.",
                level=messages.WARNING
            )
            return

        # Check sender configuration
        if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
            print("EMAIL FAILED: SMTP credentials are missing")

            self.message_user(
                request,
                "Order updated, but Gmail SMTP credentials are missing.",
                level=messages.ERROR
            )
            return

        try:
            print("SENDING EMAIL NOW...")

            sent = send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[obj.user.email],
                fail_silently=False
            )

            print("EMAIL SEND RESULT:", sent)

            if sent == 1:
                self.message_user(
                    request,
                    f"{obj.status} email successfully sent to {obj.user.email}.",
                    level=messages.SUCCESS
                )
            else:
                self.message_user(
                    request,
                    "Order updated, but email was not sent.",
                    level=messages.WARNING
                )

        except Exception as e:

            print("ORDER STATUS EMAIL ERROR:", repr(e))

            self.message_user(
                request,
                f"Order updated, but email failed: {str(e)}",
                level=messages.ERROR
            )

        print("========== END ORDER EMAIL DEBUG ==========\n")
