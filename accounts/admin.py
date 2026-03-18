# accounts/admin.py
from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'rating', 'solved', 'country', 'created_at')
    list_filter = ('role', 'country')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'rating', 'solved')

    actions = ['promote_to_setter', 'promote_to_admin']

    @admin.action(description='Promote selected users to Problem Setter')
    def promote_to_setter(self, request, queryset):
        queryset.update(role='setter')
        self.message_user(request, "Selected users have been promoted to Problem Setters.")

    @admin.action(description='Promote selected users to Administrator')
    def promote_to_admin(self, request, queryset):
        queryset.update(role='admin')
        self.message_user(request, "Selected users have been promoted to Administrators.")
