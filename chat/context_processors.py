from .models import Message

def unread_message_count(request):
    if request.user.is_authenticated:
        count = Message.objects.filter(
            is_seen=False
        ).exclude(sender=request.user).count()
    else:
        count = 0

    return {
        'unread_count': count
    }
