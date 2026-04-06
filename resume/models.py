from django.contrib.auth.models import User
from django.db import models
from PIL import Image, ImageOps

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    summary = models.TextField()
    image = models.ImageField(upload_to='images/', blank=True, null=True)

    headline = models.CharField(max_length=255, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    github = models.URLField(blank=True)

    def __str__(self):
        return self.user.username

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # Save original image first

        if self.image:
            img = Image.open(self.image.path)
            img = img.convert("RGB")  # ensures JPEG compatibility

            # Resize + crop to passport size (413x531 px)
            passport_size = (413, 531)
            img = ImageOps.fit(img, passport_size, Image.LANCZOS)

            # Save with optimized settings for smaller file size
            img.save(
                self.image.path,
                format='JPEG',
                quality=85,   # quality: 0-100, 85 is usually visually lossless
                optimize=True,
                progressive=True
            )

class Education(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    institution = models.CharField(max_length=255)
    degree = models.CharField(max_length=255)
    start_year = models.IntegerField()
    end_year = models.IntegerField()

    def __str__(self):
        return self.institution


class Experience(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    company = models.CharField(max_length=255)
    position = models.CharField(max_length=255)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.company


class Skill(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
    
class Other(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255, blank=True, null=True)  # 👈 user-defined section title
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.title if self.title else self.name