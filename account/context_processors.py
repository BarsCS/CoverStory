from django.http import HttpRequest


def user_avatar(request: HttpRequest):
    avatar_url = None

    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)

        if profile:
            avatar_url = profile.avatar.url

    return {
        "avatar_url": avatar_url
    }
    