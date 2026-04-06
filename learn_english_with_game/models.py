from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

class Vocabulary(models.Model):
    word = models.CharField(max_length=200)
    cefr = models.CharField(max_length=10)
    definition = models.TextField()
    example = models.TextField(blank=True)
    level = models.IntegerField(db_index=True)

    def __str__(self):
        return f"{self.word} (L{self.level})"


class GameSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    score = models.IntegerField(default=0)
    correct_answers = models.IntegerField(default=0)
    current_level = models.IntegerField(default=1)
    lives = models.IntegerField(default=3)

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        if self.user:
            return f"{self.user.get_full_name() or self.user.username} - {self.score}"
        return f"Guest - {self.score}"