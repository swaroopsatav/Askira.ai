from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.template.loader import render_to_string
from .models import StudySession, ChallengeCompletion, Challenge, UserChallenge, ChallengeProgress
from django.contrib.auth.decorators import login_required
import datetime
import io
from docx import Document
from xhtml2pdf import pisa

@login_required
def download_study_history_pdf(request):
    user = request.user
    sessions = StudySession.objects.filter(user=user).order_by('-date')
    challenges = ChallengeCompletion.objects.filter(user=user)

    html = render_to_string('progress/report_template.html', {
        'user': user,
        'sessions': sessions,
        'challenges': challenges,
    })

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="study_history.pdf"'
    pisa.CreatePDF(io.StringIO(html), dest=response)
    return response

@login_required
def download_study_history_word(request):
    user = request.user
    sessions = StudySession.objects.filter(user=user).order_by('-date')
    challenges = ChallengeCompletion.objects.filter(user=user)

    doc = Document()
    doc.add_heading(f"Study History for {user.username}", 0)

    doc.add_heading("Study Sessions", level=1)
    for session in sessions:
        doc.add_paragraph(f"{session.date}: {session.duration_minutes} mins - {session.notes}")

    doc.add_heading("Challenges Completed", level=1)
    for ch in challenges:
        doc.add_paragraph(f"{ch.challenge.name} - Completed on {ch.completed_on}")

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    response = HttpResponse(buffer.read(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    response['Content-Disposition'] = 'attachment; filename=study_history.docx'
    return response

@login_required
def join_challenge(request, challenge_id):
    challenge = get_object_or_404(Challenge, id=challenge_id)
    UserChallenge.objects.get_or_create(user=request.user, challenge=challenge)
    return redirect('challenge_detail', challenge_id=challenge.id)

@login_required
def mark_progress(request, user_challenge_id):
    user_challenge = get_object_or_404(UserChallenge, id=user_challenge_id, user=request.user)
    today = datetime.timezone.now().date()

    progress, created = ChallengeProgress.objects.get_or_create(
        user_challenge=user_challenge, date=today,
        defaults={'completed': True}
    )

    if not created:
        progress.completed = True
        progress.save()

    return redirect('challenge_progress', user_challenge_id=user_challenge.id)

from django.db.models import Count

def get_weekly_progress(user):
    start_of_week = datetime.timezone.now().date() - datetime.timedelta(days=datetime.timezone.now().date().weekday())
    end_of_week = start_of_week + datetime.timedelta(days=6)

    return ChallengeProgress.objects.filter(
        user_challenge__user=user,
        date__range=[start_of_week, end_of_week]
    ).values('user_challenge').annotate(days_completed=Count('id'))
