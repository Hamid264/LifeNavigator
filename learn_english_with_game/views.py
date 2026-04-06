# game/views.py
import random
from django.shortcuts import render, redirect, get_object_or_404
from .models import Vocabulary, GameSession
from django.contrib.auth.decorators import login_required

@login_required
def start_game(request):
    game = GameSession.objects.create(user=request.user)
    request.session['game_id'] = game.id
    return redirect('learn_english_with_game:play')

@login_required
def play(request):
    game_id = request.session.get('game_id')
    if not game_id:
        return redirect('learn_english_with_game:start_game')

    game = get_object_or_404(GameSession, id=game_id)

    if request.method == "POST":
        # Retrieve question id from session
        question_id = request.session.get('question_id')
        if not question_id:
            return redirect('learn_english_with_game:play')

        question = get_object_or_404(Vocabulary, id=question_id)

        selected_id = request.POST.get('answer')
        if not selected_id:
            return redirect('learn_english_with_game:play')

        try:
            selected = Vocabulary.objects.get(id=int(selected_id))
        except (Vocabulary.DoesNotExist, ValueError):
            return redirect('learn_english_with_game:play')

        # Check answer
        if selected.definition == question.definition:
            game.score += 10
            game.correct_answers += 1
        else:
            game.lives -= 1

        # Level up
        if game.correct_answers >= 20:
            game.current_level += 1
            game.correct_answers = 0

        # Game over
        if game.lives <= 0:
            return redirect('learn_english_with_game:game_over')

        game.save()
        return redirect('learn_english_with_game:play')

    else:
        # GET request: generate new question
        words = Vocabulary.objects.filter(level=game.current_level)
        if not words.exists():
            return redirect('learn_english_with_game:game_over')

        question = random.choice(words)
        wrong_options = list(words.exclude(id=question.id).order_by('?')[:3])
        options = wrong_options + [question]
        random.shuffle(options)

        # Store question id in session
        request.session['question_id'] = question.id

    return render(request, 'play.html', {
        'question': question,
        'options': options,
        'game': game
    })

@login_required
def game_over(request):
    game_id = request.session.get('game_id')
    if not game_id:
        return redirect('learn_english_with_game:start_game')

    game = get_object_or_404(GameSession, id=game_id)
    return render(request, 'game_over.html', {'game': game})

@login_required
def leaderboard(request):
    top_players = GameSession.objects.order_by('-score')[:10]
    return render(request, 'leaderboard.html', {'players': top_players})