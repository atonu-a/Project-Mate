from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from phonenumber_field.modelfields import PhoneNumberField

DEFAULT_PROFILE_PIC_URL = (
    "https://res.cloudinary.com/ddrochzoq/image/upload/default_mdzqdy.svg"
)

# Create your models here.
class Skill(models.Model):
    name = models.CharField(max_length=255, unique=True)
    
    
    def __str__(self) :
        return self.name
class Field(models.Model):
    name = models.CharField(max_length=255, unique=True)
    
    
    def __str__(self) :
        return self.name

    
class Profile(models.Model):
    
    PRIVACY =(
        ("Public", "Public"),
        ("Private", "Private")
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    headline = models.CharField(max_length=255, blank=True)
    fields = models.ManyToManyField(Field, related_name="profiles", blank=True)
    skills = models.ManyToManyField(Skill, related_name="profiles", blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True, default="Remote")
    institute = models.CharField(max_length=100, blank=True, null=True, default="Independent")
    url = models.URLField(blank=True, null=True)
    bio = models.CharField(blank=True, null=True, max_length=150)
    github = models.URLField(blank=True, null=True)
    whatsapp = PhoneNumberField()
    linkedin = models.URLField(blank=True, null=True)
    
    privacy = models.CharField(choices=PRIVACY, max_length=10, default="Public") 
       
    profile_pic = models.ImageField(upload_to='images',blank=True, null=True,  default="default_mdzqdy.svg")
    cover_pic = models.ImageField(upload_to='images', blank=True, null=True)
    
    def save(self, *args, **kwargs):
        if not self.profile_pic:
            self.profile_pic = 'default_mdzqdy.svg'
        super().save(*args, **kwargs)

    @property
    def profile_pic_url(self):
        if (
            not self.profile_pic
            or self.profile_pic.name.rsplit("/", 1)[-1] == "default_mdzqdy.svg"
        ):
            return DEFAULT_PROFILE_PIC_URL
        return self.profile_pic.url

    def __str__(self) :
        return self.user.username
    


class ProfileView(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="views")
    viewer = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    viewed_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self) -> str:
        return f"{self.viewer} viewed {self.profile}'s profile"
    
    
class ProfileReview(models.Model):
    profile =  models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="reviews")
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reviewed")
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    review_msg = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.reviewer.username
    
    