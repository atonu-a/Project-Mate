from django.contrib import admin
from .models import *

admin.site.register(Profile)
admin.site.register(Skill)
admin.site.register(Field)
admin.site.register(ProfileView)
admin.site.register(ProfileReview)

# Register your models here.
