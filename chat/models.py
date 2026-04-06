from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from PIL import Image
from io import BytesIO
from django.core.files.base import ContentFile


class Conversation(models.Model):
    participants = models.ManyToManyField(User)

    def __str__(self):
        return f"Conversation {self.id}"


class Message(models.Model):
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(blank=True)
    image = models.ImageField(upload_to='chat_images/', blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_seen = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']
        indexes = [
            models.Index(fields=['conversation', 'is_seen']),
            models.Index(fields=['timestamp']),
        ]

    def __str__(self):
        return f"{self.sender.username}: {self.content[:20]}"

    # ✅ Validate image size
    def clean(self):
        if self.image and self.image.size > 5 * 1024 * 1024:
            raise ValidationError("Image too large (max 5MB)")

    # ✅ Resize + compress image before saving
    def save(self, *args, **kwargs):
        if self.image:
            try:
                img = Image.open(self.image)

                # Convert to RGB (important for PNG with transparency)
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")

                # Resize (max 400x400)
                max_size = (400, 400)
                img.thumbnail(max_size, Image.LANCZOS)

                # Compress image
                buffer = BytesIO()
                img.save(buffer, format='JPEG', quality=70)

                # Replace image with compressed version
                file_name = self.image.name.split('.')[0] + ".jpg"
                self.image = ContentFile(buffer.getvalue(), name=file_name)

            except Exception as e:
                print("Image processing error:", e)

        super().save(*args, **kwargs)