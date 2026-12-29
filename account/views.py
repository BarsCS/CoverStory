from django.core.files import uploadedfile
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.contrib.auth.password_validation import validate_password
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage

from .models import Profile, Follow
from .forms import UserRegisterForm, ProfileRegisterForm
from django.db.models import Prefetch

from book.models import UserBook, UserBookshelf, Book


@login_required
def bookshelf(request: HttpRequest, slug = "General"):

    #Get all bookshelves
    bookshelves = UserBookshelf.objects.filter(user = request.user)

    bookshelf = bookshelves.filter(slug = slug).first()

    if not bookshelf:
        return
    
    #Get books of specific bookshelf
    user_books = bookshelf.user_books.all()\

    books = Book.objects.filter(id__in = user_books.values_list("book", flat=True))

    paginator = Paginator(books, 24)
    page_number = request.GET.get('page', 1)
    page = paginator.get_page(page_number)

    try:
        books = paginator.page(page)  # type: ignore

    except PageNotAnInteger:
        books = paginator.page(1)

    except EmptyPage:
        books = paginator.page(paginator.num_pages)

    if request.htmx:
        return render(
                request,
                "books/list.html",
                {
                    "books": books,
                    "page": page
                }
            )

    return render(
        request,
        "profiles/my_shelves.html",
        {
            "bookshelves": bookshelves,
            "books": books,
            "bookshelf": bookshelf,
            "page": page
        }
    )


@login_required
@require_POST
def edit_profile(request: HttpRequest):

    profile_image = request.FILES.get("avatar")

    if not profile_image:
        return JsonResponse({"status": "Failed"}, status=400)
    
    profile = Profile.objects.get(user__username = request.user.username)

    profile.avatar = profile_image

    profile.save(update_fields=['avatar'])

    return JsonResponse({"status": "OK"})

def register(request: HttpRequest):

    if request.method == "POST":

        user_form = UserRegisterForm(request.POST)
        profile_form = ProfileRegisterForm(request.POST)

        if user_form.is_valid() and profile_form.is_valid():

            user: User = user_form.save(commit=False)

            user.set_password(user_form.cleaned_data["password2"])

            user.save()

            profile = profile_form.save(commit=False)

            profile.user = user

            profile.save()

            return redirect("account:login")

    else:
        user_form = UserRegisterForm()
        profile_form = ProfileRegisterForm()

    return render(
        request,
        "registration/register.html",
        {
            "user_form": user_form,
            "profile_form": profile_form,
        },
    )


def profile(request: HttpRequest, username):

    profile = get_object_or_404(Profile, user__username=username)

    bookshelves = UserBookshelf.objects.filter(user__profile = profile).all()

    return render(
        request, "profiles/profile.html", {"profile": profile, 'bookshelves': bookshelves}
    )


@require_POST
@login_required
def follow(request: HttpRequest):

    action = request.POST.get("action")
    profile_id = request.POST.get("profile_id")

    if action and profile_id:
        try:
            profile_id = int(profile_id)
            profile_to = Profile.objects.get(id=profile_id)
            profile_from = Profile.objects.get(user_id=request.user.pk)

            if profile_to == profile_from:
                return JsonResponse(
                    {"status": "error", "detail": "Cannot follow yourself"}, status=400
                )

        except ValueError:
            return JsonResponse(
                    {
                        "status": "error",
                        "detail": "Provide numeric ID",
                    },
                    status=400,
                )

        except (Profile.DoesNotExist, Profile.MultipleObjectsReturned):
            return JsonResponse(
                {
                    "status": "error",
                    "detail": "Profile doesn't exist or multiple objects was returned",
                },
                status=404,
            )

        if action == "follow":
            try:
                Follow.objects.create(user_from=profile_from, user_to=profile_to)
            except IntegrityError:
                return JsonResponse(
                    {"status": "error", "detail": "This relationship already exists"},
                    status=400,
                )
        elif action == "unfollow":
            Follow.objects.filter(user_from=profile_from, user_to=profile_to).delete()
        else:
            return JsonResponse(
                {"status": "error", "detail": "Incorrect action"}, status=400
            )

        return JsonResponse({"status": "ok"}, status=200)

    return JsonResponse(
        {"status": "error", "detail": "Action or id isn't provided"}, status=400
    )