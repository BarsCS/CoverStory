from django.db.models.signals import pre_save
from django.dispatch import receiver

# from book.models import Book

# @receiver(pre_save, sender=Book, dispatch_uid="update_average_rating")
# def average_rating(sender, instance, **kwargs):
#     pass