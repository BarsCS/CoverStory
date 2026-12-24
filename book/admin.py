from django.contrib import admin

from .models import Book, UserBook, Review, UserBookshelf


@admin.register(UserBookshelf)
class UserBookshelfAdmin(admin.ModelAdmin):
    list_display_links = []
    list_display = [
        'name',
        'description',
        'user'
    ]

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display_links = []
    list_display = [
        'title',
        'slug',
        'author',
        'published_date',
        'annotation',
    ]
    list_filter = ['genre']
    prepopulated_fields = {
        'slug': ('title', 'author')
    }

class ReviewInline(admin.StackedInline):
    model = Review
    extra = 1
    fields = ['review', 'is_published', 'published', 'updated']
    readonly_fields = ['published', 'updated']

@admin.register(UserBook)
class UserBookAdmin(admin.ModelAdmin):
    list_display_links = []
    list_display = [
        'user',
        'book',
        'rate',
        'status',
        'notes',
    ]
    list_filter = ['status', 'rate']
    inlines = [ReviewInline]