from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from complaint.models import Complaint, ComplaintHistory
from notification.models import Notification
from evidence.models import Evidence

def officer_login(request):
    if request.user.is_authenticated:
        if hasattr(request.user, 'profile') and request.user.profile.role == 'officer':
            return redirect('cyber_officer:officer_dashboard')
        return redirect('home')
        
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if hasattr(user, 'profile') and user.profile.role == 'officer':
                auth_login(request, user)
                messages.success(request, f"Welcome back, Officer {user.username}!")
                return redirect('cyber_officer:officer_dashboard')
            else:
                messages.error(request, "Access denied. Only authorized officers can log in here.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'cyber_officer/login.html', {'form': form})

@login_required
def officer_logout(request):
    auth_logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('cyber_officer:officer_login')

@login_required
def officer_dashboard(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'officer':
        messages.error(request, "Access denied. Officer profile required.")
        return redirect('home')
        
    assigned = Complaint.objects.filter(assigned_officer=request.user).order_by('-created_at')
    
    # Filter/Search assigned complaints
    status_filter = request.GET.get('status')
    crime_filter = request.GET.get('crime_type')
    search_query = request.GET.get('q')
    
    if status_filter:
        assigned = assigned.filter(status=status_filter)
    if crime_filter:
        assigned = assigned.filter(crime_type=crime_filter)
    if search_query:
        assigned = assigned.filter(title__icontains=search_query) | assigned.filter(complaint_id__icontains=search_query)
        
    total_assigned = assigned.count()
    pending = assigned.filter(status__in=['under_review', 'assigned', 'investigation']).count()
    completed = assigned.filter(status__in=['resolved', 'closed']).count()
    
    # Priority cases (submitted, assigned or under review, ordered by date)
    priority_complaints = assigned.filter(status__in=['submitted', 'under_review', 'assigned']).order_by('incident_date')[:5]
    
    context = {
        'total_assigned': total_assigned,
        'pending_investigations': pending,
        'completed_cases': completed,
        'priority_complaints': priority_complaints,
        'assigned_complaints': assigned,
        'status_choices': Complaint.STATUS_CHOICES,
        'crime_choices': Complaint.CRIME_CHOICES,
        'status_filter': status_filter,
        'crime_filter': crime_filter,
        'search_query': search_query,
    }
    return render(request, 'cyber_officer/dashboard.html', context)

@login_required
def officer_complaint_detail(request, complaint_id):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'officer':
        messages.error(request, "Access denied.")
        return redirect('home')
        
    complaint = get_object_or_404(Complaint, complaint_id=complaint_id, assigned_officer=request.user)
    evidences = complaint.evidences.all()
    history = complaint.history.all().order_by('-created_at')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        notes = request.POST.get('notes', '').strip()
        
        if action == 'start_investigation':
            complaint.status = 'investigation'
            complaint.save()
            ComplaintHistory.objects.create(
                complaint=complaint,
                status='investigation',
                notes='Investigation started by officer.',
                updated_by=request.user
            )
            Notification.objects.create(
                user=complaint.user,
                complaint=complaint,
                message=f"Investigation Notification: Officer has started investigating your case ({complaint.complaint_id})."
            )
            messages.success(request, "Investigation started.")
            
        elif action == 'update_status':
            new_status = request.POST.get('status')
            complaint.status = new_status
            complaint.status_notes = notes
            complaint.save()
            
            ComplaintHistory.objects.create(
                complaint=complaint,
                status=new_status,
                notes=notes,
                updated_by=request.user
            )
            
            # Send status change notification
            Notification.objects.create(
                user=complaint.user,
                complaint=complaint,
                message=f"Status Change Notification: Your case ({complaint.complaint_id}) status updated to '{complaint.get_status_display()}'."
            )
            
            # Send specific resolution/closed notification
            if new_status in ['resolved', 'closed']:
                Notification.objects.create(
                    user=complaint.user,
                    complaint=complaint,
                    message=f"Resolution Notification: Your case ({complaint.complaint_id}) has been marked as {complaint.get_status_display()}."
                )
                
            messages.success(request, f"Case status updated successfully.")
            
        elif action == 'add_remark':
            ComplaintHistory.objects.create(
                complaint=complaint,
                status=complaint.status,
                notes=notes,
                updated_by=request.user
            )
            messages.success(request, "Remarks recorded.")
            
        elif action == 'request_info':
            complaint.status = 'under_review'
            complaint.save()
            ComplaintHistory.objects.create(
                complaint=complaint,
                status='under_review',
                notes=f"ADDITIONAL INFO REQUEST: {notes}",
                updated_by=request.user
            )
            Notification.objects.create(
                user=complaint.user,
                complaint=complaint,
                message=f"Additional Information Notification: Officer requests info/evidence for case {complaint.complaint_id}. Remark: {notes}"
            )
            messages.success(request, "Information request sent.")
            
        return redirect('cyber_officer:officer_complaint_detail', complaint_id=complaint.complaint_id)
        
    context = {
        'complaint': complaint,
        'evidences': evidences,
        'history': history,
        'status_choices': Complaint.STATUS_CHOICES,
    }
    return render(request, 'cyber_officer/complaint_detail.html', context)
