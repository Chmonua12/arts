from django.contrib import admin
from .models import Artist, Painting, Genre

class ArtistAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'country']
    search_fields = ['first_name', 'last_name']

class PaintingAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist', 'year']
    search_fields = ['title', 'artist__first_name']

class GenreAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

# Регистрируем модели
admin.site.register(Artist, ArtistAdmin)
admin.site.register(Painting, PaintingAdmin)
admin.site.register(Genre, GenreAdmin)