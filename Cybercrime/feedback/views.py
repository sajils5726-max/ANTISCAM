from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from complaint.models import Complaint
from .forms import FeedbackForm
from .models import Feedback

@login_required
def submit_feedback(request, complaint_id):
    complaint = get_object_or_404(Complaint, complaint_id=complaint_id, user=request.user)
    
    # Only allow feedback for resolved or closed complaints
    if complaint.status not in ['resolved', 'closed']:
        messages.error(request, "Feedback can only be submitted after the complaint is resolved or closed.")
        return redirect('complaint_detail', complaint_id=complaint.complaint_id)
        
    # Prevent duplicate submissions
    if hasattr(complaint, 'feedback'):
        messages.warning(request, "You have already submitted feedback for this complaint.")
        return redirect('complaint_detail', complaint_id=complaint.complaint_id)

    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.complaint = complaint
            feedback.user = request.user
            feedback.save()
            messages.success(request, "Thank you! Your feedback has been submitted successfully.")
            return redirect('complaint_detail', complaint_id=complaint.complaint_id)
    else:
        form = FeedbackForm()
        
    return render(request, 'complaint/feedback_submit.html', {'form': form, 'complaint': complaint})

@login_required
def submit_general_feedback(request):
    if request.method == 'POST':
        rating = request.POST.get('rating')
        comments = request.POST.get('comments')
        
        if rating and comments:
            Feedback.objects.create(
                user=request.user,
                rating=int(rating),
                comments=comments
            )
            messages.success(request, "Thank you! Your feedback has been submitted successfully.")
        else:
            messages.error(request, "Please provide both a rating and comments.")
            
    return redirect('dashboard')

@login_required
def feedback_history(request):
    feedbacks = Feedback.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'feedback/feedback_history.html', {'feedbacks': feedbacks})

