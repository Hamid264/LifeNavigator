from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Conversation, Message
from django.db.models import Count, Q

@login_required
def chat_room(request, room_id):
    conversation = get_object_or_404(Conversation, id=room_id)

    if request.method == 'POST':
        content = request.POST.get('content')
        image = request.FILES.get('image')

        if content or image:
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                content=content,
                image=image
            )

        return redirect('chat:chat_room', room_id=room_id)

    messages = Message.objects.filter(conversation=conversation)

    # mark seen
    Message.objects.filter(
        conversation=conversation,
        is_seen=False
    ).exclude(sender=request.user).update(is_seen=True)

    return render(request, 'chat.html', {
        'room_id': room_id,
        'messages': messages
    })

@login_required
def start_chat(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    current_user = request.user

    conversation = Conversation.objects.filter(
        participants=current_user
    ).filter(
        participants=other_user
    ).first()

    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.add(current_user, other_user)

    return redirect('chat:chat_room', room_id=conversation.id)

@login_required
def user_list(request):
    query = request.GET.get('q', '').strip()

    users = User.objects.exclude(id=request.user.id)

    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(profile__phone__icontains=query)  # assuming phone is in Profile model
        )

    return render(request, 'user_search.html', {
        'users': users,
        'query': query
    })

@login_required
def inbox(request):
    user = request.user

    # Fetch conversations with unseen message count
    conversations = (
        Conversation.objects.filter(participants=user)
        .annotate(
            unseen_count=Count(
                'messages',
                filter=Q(messages__is_seen=False) & ~Q(messages__sender=user)
            )
        )
        .distinct()
    )

    inbox_data = []

    for convo in conversations:
        # Get the latest message
        last_message = convo.messages.order_by('-timestamp').first()

        # Identify the other participant
        other_user = convo.participants.exclude(id=user.id).first()
        if not other_user:
            continue

        inbox_data.append({
            'conversation': convo,
            'other_user': other_user,
            'last_message': last_message,
            'unseen_count': convo.unseen_count
        })

    return render(request, 'inbox.html', {
        'inbox_data': inbox_data
    })