from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from .models import Trip, Profile, JoinRequest
from .questions import COMPATIBILITY_QUESTIONS

def calculate_match_rate(answers_1, answers_2):
    """Алгоритм мэтчинга: считает % совпадающих ответов на вопросы"""
    if not answers_1 or not answers_2:
        return 50 # Если кто-то не прошел тест, даем базовые 50%
        
    matches = 0
    total_questions = len(COMPATIBILITY_QUESTIONS)
    
    for q in COMPATIBILITY_QUESTIONS:
        q_id = q["id"]
        if answers_1.get(q_id) == answers_2.get(q_id):
            matches += 1
            
    return int((matches / total_questions) * 100)


def trip_list(request):
    """Отображение всех доступных поездок с расчетом совместимости"""
    trips = Trip.objects.filter(is_active=True)
    
    user_profile = None
    if request.user.is_authenticated:
        user_profile = Profile.objects.filter(user=request.user).first()
        
    for trip in trips:
        if user_profile and user_profile.quiz_answers:
            creator_profile = Profile.objects.filter(user=trip.creator).first()
            if creator_profile and creator_profile.quiz_answers:
                trip.match_rate = calculate_match_rate(user_profile.quiz_answers, creator_profile.quiz_answers)
            else:
                trip.match_rate = 50
        else:
            trip.match_rate = 50
            
    return render(request, 'trips/trip_list.html', {'trips': trips})


@login_required
def take_quiz(request):
    """Отображение и сохранение теста совместимости"""
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == "POST":
        user_answers = {}
        for q in COMPATIBILITY_QUESTIONS:
            q_id = q["id"]
            user_answers[q_id] = request.POST.get(q_id)
            
        profile.quiz_answers = user_answers
        profile.save()
        return redirect('trip_list')
        
    return render(request, 'trips/quiz.html', {'questions': COMPATIBILITY_QUESTIONS})


def login_view(request):
    """Логика авторизации пользователя на сайте"""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('trip_list')
    else:
        form = AuthenticationForm()
    return render(request, 'trips/login.html', {'form': form})



@login_required
def create_trip(request):
    """Создание новой поездки прямо на сайте"""
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        max_slots = request.POST.get('max_slots')
        
        Trip.objects.create(
            title=title,
            description=description,
            creator=request.user,
            start_date=start_date,
            end_date=end_date,
            max_slots=max_slots
        )
        return redirect('trip_list')
        
    return render(request, 'trips/create_trip.html')


@login_required
def apply_trip(request, trip_id):
    """Отправка заявки (отклика) на поездку"""
    trip = get_object_or_404(Trip, id=trip_id)
    
    if trip.creator == request.user:
        return redirect('trip_list')
        
    existing_request = JoinRequest.objects.filter(trip=trip, user=request.user).first()
    if not existing_request:
        user_profile = Profile.objects.filter(user=request.user).first()
        creator_profile = Profile.objects.filter(user=trip.creator).first()
        
        rate = 50
        if user_profile and creator_profile:
            rate = calculate_match_rate(user_profile.quiz_answers, creator_profile.quiz_answers)
            
        JoinRequest.objects.create(
            trip=trip,
            user=request.user,
            compatibility_rate=rate
        )
        
    return redirect('trip_list')
