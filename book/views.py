from datetime import timedelta

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_list_or_404, get_object_or_404, render
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.db.models.aggregates import Count
from django.db.models import F, Q

from book.models import Book, BookView, UserBook, Review, UserBookshelf

def home(request: HttpRequest):

    popular_books = Book.objects.annotate(
        users_count=Count("book_users", distinct=True),
        reviews_count=Count(
            "book_users__reviews",
            filter=Q(
                book_users__reviews__is_published=Review.Status.PUBLISHED
            ),
            distinct=True,
        ),
        popularity = 0.7*F("users_count") + 0.6*F("reviews_count") + 0.5*F("views")
        ,
    ).order_by("-average_rating", "-popularity")

    date = timezone.now() - timedelta(days=7)

    trending_books = Book.objects.annotate(
        users_count=Count("book_users", distinct = True),
        reviews_count=Count(
            "book_users__reviews",
            filter=Q(
                book_users__reviews__is_published = Review.Status.PUBLISHED,
                book_users__reviews__published_at__gte = date
            ),
            distinct=True,
        )
    ).order_by("-reviews_count", "-users_count")

    return render(
        request,
        "books/home.html",
        {
            "popular_books": popular_books,
            "trending_books": trending_books
        }
    )


def book_list(request: HttpRequest):

    genre_slug = request.GET.get("genre")

    books = Book.objects.all().order_by("-views")
    genres = Book.genre.all()
    if genre_slug:
        books = books.filter(genre__slug=genre_slug)

    books = books.prefetch_related("genre")

    paginator = Paginator(books, 24)
    page = request.GET.get("page")
    books_only = request.GET.get("books_only")

    try:
        books = paginator.page(page)  # type: ignore

    except PageNotAnInteger:
        books = paginator.page(1)

    except EmptyPage:
        if books_only:
            return HttpResponse("")

        books = paginator.page(paginator.num_pages)

    if books_only:
        return render(
            request,
            "books/list.html",
            {"section": "books", "books": books, "genres": genres},
        )

    return render(
        request,
        "books/book_list.html",
        {"section": "books", "books": books, "genres": genres},
    )


def filter_by_genre(request: HttpRequest, genre_slug):

    genre = Book.genre.filter(slug=genre_slug)
    books = Book.objects.filter(genre__in=genre).all()

    return books


@login_required
@require_POST
def review(request: HttpRequest):

    book_id = request.POST.get("book_id")
    review = request.POST.get("review")

    if book_id and review:  # Check if data was sent
        if len(review.strip()) == 0 or len(review) > 4000:
            return JsonResponse(
                {"status": "error", "message": "Review is blank"}, status=400
            )

        try:  # Try to get book and related userbook to apply it to the review later
            book_id = int(book_id)
            book = Book.objects.get(id=book_id)
            userbook = UserBook.objects.get(book=book, user=request.user)

            if not userbook.rate:
                return JsonResponse(
                    {"status": "error", "message": "You have to rate the book"}, status=400
                )

        except ValueError:
            return JsonResponse(
                {"status": "error", "message": "Provide numeric ID"}, status=400
            )
        
        except Book.DoesNotExist:
            return JsonResponse(
                {"status": "error", "message": "Book doesn't exist"}, status=400
            )

        except ValueError:
            return JsonResponse(
                {"status": "error", "message": "ID has to be numeric"}, status=400
            )

        except UserBook.DoesNotExist:
            return JsonResponse(
                {"status": "error", "message": "You have to rate the book"}, status=400
            )

        except UserBook.MultipleObjectsReturned:
            return JsonResponse(
                {"status": "error", "message": "Returned more than one UserBook"},
                status=400,
            )

        if book:
            Review.objects.update_or_create(
                userbook=userbook,
                defaults={
                    "review": review,
                    "is_published": Review.Status.PUBLISHED,
                },
            )

        return JsonResponse(
            {
                "status": "ok",
                "message": "success",
                "review": review,
                "username": request.user.username,
                "avatar": request.user.profile.avatar.url
            },
            status=200,
        )

    return JsonResponse(
        {"status": "error", "message": "The review or book_id wasn't provided"},
        status=400,
    )


def book_detail(request: HttpRequest, slug):

    book = get_object_or_404(Book, slug=slug)
    rate = None
    userbook = None

    has_reviewed = False
    has_userbook = False


    if request.user.is_authenticated:

        userbook = UserBook.objects.filter(user=request.user, book=book).first()

        has_reviewed = Review.objects.filter(
            userbook__user=request.user, userbook__book=book
        ).exists()

        has_userbook = UserBook.objects.filter(user=request.user, book=book).exists()

        rate = userbook.rate if userbook else None

    else:
        if not request.session.session_key:
            request.session.create()

    reviews = Review.published.filter(userbook__book__id=book.pk)

    if request.user.is_authenticated:
        _, created = BookView.objects.get_or_create(user=request.user, book=book)
        if created:
            Book.objects.filter(pk=book.pk).update(views=F("views") + 1)

    return render(
        request,
        "books/book/detail.html",
        {
            "book": book,
            "rate": rate,
            "reviews": reviews,
            "has_reviewed": has_reviewed,
            "has_userbook": has_userbook,
        },
    )


@login_required
@require_POST
def book_rate(request: HttpRequest):

    book_id = request.POST.get("book_id")

    try:
        rate = int(request.POST.get("rate", ""))
    except ValueError:
        return JsonResponse({"status": "error"}, status=400)

    if rate not in UserBook.Rating.values:
        return JsonResponse({"status": "error"}, status=400)

    if book_id and rate:

        try:
            book = Book.objects.get(id=book_id)

            userbook, is_created = UserBook.objects.update_or_create(
                user=request.user, book=book, defaults={"rate": rate}
            )

            return JsonResponse({"status": "ok"})

        except (Book.DoesNotExist, Book.MultipleObjectsReturned):
            return JsonResponse({"status": "error"}, status=400)

    return JsonResponse({"status": "error"}, status=400)
