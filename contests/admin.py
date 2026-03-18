# contests/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count
from .models import Contest, ContestProblem

class ContestProblemInline(admin.TabularInline):
    model = ContestProblem
    extra = 1
    ordering = ['order']
    fields = ('problem', 'order', 'points')

@admin.register(Contest)
class ContestAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'get_status', 'start_time', 'end_time', 
        'participant_count', 'is_public', 'is_rated'
    )
    list_filter = ('is_public', 'is_rated')
    search_fields = ('title', 'description')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ContestProblemInline]
    readonly_fields = ('created_at',)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(_participant_count=Count('participants'))

    def participant_count(self, obj):
        return getattr(obj, '_participant_count', obj.participants.count())
    participant_count.short_description = 'Participant Count'
    participant_count.admin_order_field = '_participant_count'

    def get_status(self, obj):
        status = obj.status
        if status == 'active':
            color = 'green'
        elif status == 'upcoming':
            color = 'orange'
        else:
            color = 'grey'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>', 
            color, status.upper()
        )
    get_status.short_description = 'Status'
    get_status.admin_order_field = 'start_time'

@admin.register(ContestProblem)
class ContestProblemAdmin(admin.ModelAdmin):
    list_display = ('contest', 'problem', 'order', 'points')
    list_filter = ('contest',)
    search_fields = ('contest__title', 'problem__title')
