# problems/admin.py
from django.contrib import admin
from .models import Tag, Problem

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'problem_count')
    
    def problem_count(self, obj):
        return obj.problems.count()
    problem_count.short_description = 'Problems'

@admin.register(Problem)
class ProblemAdmin(admin.ModelAdmin):
    list_display = ('title', 'difficulty', 'status', 'author', 'acceptance_rate', 'created_at')
    list_filter = ('difficulty', 'status', 'tags')
    search_fields = ('title', 'statement')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('tags',)
    readonly_fields = ('created_at', 'updated_at', 'acceptance_rate')

    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'slug', 'author', 'tags')
        }),
        ('Problem Statement', {
            'fields': ('statement', 'input_format', 'output_format', 'sample_input', 'sample_output', 'editorial')
        }),
        ('Constraints', {
            'fields': ('time_limit', 'memory_limit')
        }),
        ('Status', {
            'fields': ('difficulty', 'status', 'acceptance_rate', 'created_at', 'updated_at')
        }),
    )

    def save_model(self, request, obj, form, change):
        if getattr(obj, 'author', None) is None:
            obj.author = request.user
        super().save_model(request, obj, form, change)
