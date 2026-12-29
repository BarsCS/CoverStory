from django.http import HttpRequest

from book.models import UserBookshelf


def user_avatar(request: HttpRequest):
    avatar_url = None

    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)

        if profile:
            avatar_url = profile.avatar.url

    return {
        "avatar_url": avatar_url
    }

def general_shelf(request):
    if request.user.is_authenticated:
        general = UserBookshelf.objects.filter(name="General", user=request.user).first()
        return {"general_slug": general.slug if general else ""}
    return {}