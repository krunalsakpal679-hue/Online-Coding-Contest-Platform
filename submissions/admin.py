# submissions/admin.py
from django.contrib import admin
from django.utils.html import format_html
from .models import Submission

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'user', 'problem', 'contest', 'language', 
        'colored_verdict', 'time_used', 'submitted_at'
    )
    list_filter = ('verdict', 'language', 'submitted_at')
    search_fields = ('user__username', 'problem__title')
    readonly_fields = (
        'submitted_at', 'code', 'user', 'problem', 'contest', 
        'language', 'verdict', 'time_used', 'memory_used', 'error_output'
    )
    ordering = ('-submitted_at',)

    def colored_verdict(self, obj):
        mapping = {
            'pending': 'grey',
            'AC': 'green',
            'WA': 'red',
            'TLE': 'orange',
            'MLE': 'orange',
            'RE': 'red',
            'CE': 'blue',
        }
        color = mapping.get(obj.verdict, 'black')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>', 
            color, obj.get_verdict_display()
        )
    colored_verdict.short_description = 'Verdict'
