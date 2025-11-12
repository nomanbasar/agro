from django.contrib import admin
from .models import Profile, Produce, Order, Message

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'phone', 'approved')
    list_filter = ('role', 'approved')
    actions = ['approve_users']

    def approve_users(self, request, queryset):
        queryset.update(approved=True)
    approve_users.short_description = "Approve selected users"

admin.site.register(Produce)
admin.site.register(Order)
admin.site.register(Message)