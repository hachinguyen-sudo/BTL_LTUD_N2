from django.contrib import admin
from .models import Service, Promotion, Booking, Payment, Review, Contact


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display  = ['id', 'name', 'price', 'duration_hours', 'is_active']
    list_filter   = ['is_active']
    list_editable = ['is_active']


@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display  = ['code', 'discount_percent', 'start_date', 'end_date', 'is_active']
    list_editable = ['is_active']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display  = ['id', 'customer_name', 'customer_phone',
                     'service', 'booking_date', 'time_slot', 'status']
    list_filter   = ['status', 'booking_date', 'district']
    search_fields = ['customer_name', 'customer_phone']
    # Admin chỉ được đổi status, không add thủ công
    readonly_fields = ['customer_name', 'customer_phone', 'customer_email',
                       'service', 'address', 'district', 'booking_date',
                       'time_slot', 'note', 'promotion', 'created_at']

    def has_add_permission(self, request):
        return False  # ← chặn admin tự thêm booking


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'booking', 'amount', 'method', 'status', 'paid_at']
    readonly_fields = ['booking', 'amount', 'method', 'status', 'paid_at']

    def has_add_permission(self, request):
        return False


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['id', 'reviewer_name', 'booking', 'rating', 'created_at']
    readonly_fields = ['booking', 'reviewer_name', 'rating', 'comment', 'created_at']

    def has_add_permission(self, request):
        return False


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display  = ['name', 'phone', 'email', 'created_at', 'is_read']
    list_editable = ['is_read']
    readonly_fields = ['name', 'phone', 'email', 'message', 'created_at']

    def has_add_permission(self, request):
        return False