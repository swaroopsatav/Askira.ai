from django.contrib import admin
from .models import StaticPage

class StaticPageAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'is_published', 'created_at', 'updated_at')
    list_filter = ('is_published',)
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'content')
        }),
        ('Publishing options', {
            'fields': ('is_published',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')

# Register the StaticPage model with the custom admin class
admin.site.register(StaticPage, StaticPageAdmin)
