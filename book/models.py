from decimal import Decimal

from django.db import models
from django.db.models.aggregates import Avg
from django.urls import reverse
from django.contrib.auth.models import User
from taggit.managers import TaggableManager
from django.utils.text import slugify


class Book(models.Model):

    title = models.CharField(max_length=100, db_index=True)
    slug = models.SlugField(max_length=100, unique=True)
    author = models.CharField(max_length=60)
    published_date = models.DateField()
    genre = TaggableManager(blank=True)
    annotation = models.TextField(max_length=4000)
    cover = models.ImageField(upload_to='covers/', default='no_cover.png', blank=True)
    bookmarks = models.ManyToManyField(User, related_name='user_bookmarks', blank=True)

    views = models.PositiveIntegerField(default=0)
    average_rating = models.DecimalField(max_digits=2, decimal_places=1, default=Decimal("0"))

    def __str__(self):
        return f'{self.title} by {self.author}'

    def get_absolute_url(self):
        return reverse('book:detail', args=[self.slug])


class BookView(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="book_views"
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="user_views"
    )

    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "book"],
                name="unique_user_book_view"
            )
        ]


class UserBookshelf(models.Model):

    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(max_length=4000, blank=True)

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_bookshelves')
    user_books = models.ManyToManyField("UserBook", related_name="bookshelves", blank=True)

    def __str__(self):
        return f'Bookshelf {self.name} of {self.user.username}'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    

class UserBook(models.Model):

    class Rating(models.IntegerChoices):
        TERRIBLE = 1, 'Terrible'
        POOR = 2, 'Poor'
        AVERAGE = 3, 'Average'
        VERY_GOOD = 4, 'Very Good'
        EXCELLENT = 5, 'Excellent'
    
    class Status(models.TextChoices):
        WANT_TO_READ = 'WTR', 'Want to Read'
        READING = 'READING', 'Reading'
        FINISHED = 'FINISHED', 'Finished'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_books')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='book_users')

    rate = models.PositiveSmallIntegerField(choices=Rating.choices, null=True, blank=True)
    rated_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.WANT_TO_READ)

    notes = models.TextField(max_length=4000, blank=True)

    pages_read = models.PositiveIntegerField(default=0)
    started_at = models.DateField(null=True, blank=True)
    finished_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)

        if is_new and not self.bookshelves.exists():
            default_bookshelf, _ = UserBookshelf.objects.get_or_create(name = 'General', user=self.user)

            default_bookshelf.user_books.add(self)

        average = UserBook.objects.filter(book = self.book).aggregate(average=Avg("rate", default=0))

        self.book.average_rating = Decimal(str(average["average"])) 
            
        self.book.save(update_fields=["average_rating"])
    
    
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'book'], name='unique_user_book')
        ]

    def __str__(self):
        return f'{self.book.title} - {self.user.username} - {self.rate}'


class PublishManager(models.Manager):
    def get_queryset(self) -> models.QuerySet:
        return super().get_queryset().filter(is_published = self.model.Status.PUBLISHED)


class Review(models.Model):

    class Status(models.TextChoices):
        PUBLISHED = "PB", "Published"
        DRAFT = "DR", "Draft" 

    objects = models.Manager()
    published = PublishManager()

    review = models.TextField(max_length=4000, blank=True)
    is_published = models.CharField(max_length=2, choices=Status.choices, default=Status.PUBLISHED)
    published_at = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    userbook = models.ForeignKey(UserBook, on_delete=models.CASCADE, related_name="reviews")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['userbook'], name='unique_userbook_review')
        ]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        bookshelf, _ = UserBookshelf.objects.get_or_create(
            name="Review", 
            user=self.userbook.user, 
            defaults={
                "description": "Bookshelf of books you have rated",
            }
        )

        bookshelf.user_books.add(self.userbook)

    def __str__(self):
        return f"Review for {self.userbook.book.title} by {self.userbook.user.username}"