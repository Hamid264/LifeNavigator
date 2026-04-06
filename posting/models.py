from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from PIL import Image, ImageOps
import os

def resize_image_for_post(image_path, size=(413, 531), quality=70):
    """
    Resize an image to a given size, optimize it, and compress it to reduce file size.
    """
    try:
        img = Image.open(image_path)
        img = img.convert("RGB")  # Ensure compatibility with JPEG
        img = ImageOps.fit(img, size, Image.LANCZOS)  # Fit to the given size
        img.save(
            image_path,
            format='JPEG',
            quality=quality,       # Compression quality (70 is usually good)
            optimize=True,
            progressive=True       # Progressive JPEG for faster loading
        )
    except Exception as e:
        print(f"Error compressing image {image_path}: {e}")


class Post(models.Model):
    post_title = models.CharField(max_length=200)
    post = models.TextField(max_length=1000)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    image = models.ImageField(upload_to='posts/', blank=True, null=True)
    post_created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.post_title

    def short_description(self):
        words = self.post.split()
        if len(words) > 50:
            return ' '.join(words[:30]) + '...'
        return self.post

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # Save first to ensure image file exists
        if self.image:
            resize_image_for_post(self.image.path, size=(413, 531), quality=70)

    @classmethod
    def delete_old_images(cls, days=7):
        """
        Delete images of posts older than `days`, but keep the posts themselves.
        """
        cutoff = timezone.now() - timedelta(days=days)
        old_posts = cls.objects.filter(post_created_at__lt=cutoff)
        for post in old_posts:
            if post.image:
                if os.path.exists(post.image.path):
                    os.remove(post.image.path)  # delete the file
                post.image = None
                post.save(update_fields=['image'])


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)