from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Complaint
from .forms import ComplaintForm
from evidence.models import Evidence
from notification.models import Notification

@login_required
def submit_complaint(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.user = request.user
            complaint.save()

            # Save uploaded evidence files (with validation)
            files = request.FILES.getlist('evidence_files')
            allowed_extensions = {'.png', '.jpg', '.jpeg', '.pdf', '.doc', '.docx'}
            max_size = 10 * 1024 * 1024 # 10MB
            
            for f in files:
                import os
                ext = os.path.splitext(f.name)[1].lower()
                if ext in allowed_extensions and f.size <= max_size:
                    Evidence.objects.create(complaint=complaint, file=f)

            # Create notification
            Notification.objects.create(
                user=request.user,
                complaint=complaint,
                message=f"Your complaint has been successfully registered with ID {complaint.complaint_id}."
            )

            # Create notification for all staff/superuser accounts
            from django.contrib.auth.models import User as AuthUser
            staff_users = AuthUser.objects.filter(is_staff=True)
            notifications = []
            for staff in staff_users:
                notifications.append(Notification(
                    user=staff,
                    complaint=complaint,
                    message=f"New complaint registered: ID {complaint.complaint_id} by {request.user.username}."
                ))
            if notifications:
                Notification.objects.bulk_create(notifications)

            messages.success(request, f"Complaint submitted successfully! Your Complaint ID is {complaint.complaint_id}.")
            return redirect('complaint_detail', complaint_id=complaint.complaint_id)
        else:
            messages.error(request, "Failed to submit complaint. Please check form errors.")
    else:
        form = ComplaintForm()
    return render(request, 'complaint/submit.html', {'form': form})

@login_required
def complaint_detail(request, complaint_id):
    if request.user.is_staff or request.user.is_superuser:
        complaint = get_object_or_404(Complaint, complaint_id=complaint_id)
    else:
        complaint = get_object_or_404(Complaint, complaint_id=complaint_id, user=request.user)

    evidences = complaint.evidences.all()
    has_feedback = hasattr(complaint, 'feedback')
    history = complaint.history.all().order_by('-created_at')

    context = {
        'complaint': complaint,
        'evidences': evidences,
        'has_feedback': has_feedback,
        'history': history,
    }
    return render(request, 'complaint/detail.html', context)

@login_required
def complaint_history(request):
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin_dashboard')
    complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'complaint/history.html', {'complaints': complaints})
