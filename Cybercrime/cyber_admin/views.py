from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Avg
from django.contrib.auth.models import User
from complaint.models import Complaint, CrimeCategory, ComplaintHistory
from evidence.models import Evidence
from feedback.models import Feedback
from notification.models import Notification

@staff_member_required
def admin_dashboard(request):
    total_users = User.objects.filter(is_staff=False, is_superuser=False).count()
    
    complaints = Complaint.objects.all()
    total_complaints = complaints.count()
    pending_investigations = complaints.filter(status='under_investigation').count()
    pending_cases = complaints.filter(status='pending').count()
    resolved_cases = complaints.filter(status='resolved').count()
    closed_cases = complaints.filter(status='closed').count()
    
    recent_complaints = complaints.order_by('-created_at')[:10]
    
    # 1. Status breakdown
    status_stats = list(complaints.values('status').annotate(count=Count('status')))
    status_map = dict(Complaint.STATUS_CHOICES)
    status_chart_data = {
        'labels': [status_map.get(item['status'], item['status']).title() for item in status_stats],
        'values': [item['count'] for item in status_stats],
    }
    
    # 2. Crime Type breakdown
    crime_stats = list(complaints.values('crime_type').annotate(count=Count('crime_type')))
    crime_map = dict(Complaint.CRIME_CHOICES)
    crime_chart_data = {
        'labels': [crime_map.get(item['crime_type'], item['crime_type']) for item in crime_stats],
        'values': [item['count'] for item in crime_stats],
    }

    context = {
        'total_users': total_users,
        'total_complaints': total_complaints,
        'pending_investigations': pending_investigations,
        'pending_cases': pending_cases,
        'resolved_cases': resolved_cases,
        'closed_cases': closed_cases,
        'recent_complaints': recent_complaints,
        'status_chart_data': status_chart_data,
        'crime_chart_data': crime_chart_data,
    }
    return render(request, 'cyber_admin/dashboard.html', context)

@staff_member_required
def admin_complaint_list(request):
    complaints = Complaint.objects.all().order_by('-created_at')
    
    status_filter = request.GET.get('status')
    crime_filter = request.GET.get('crime_type')
    
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    if crime_filter:
        complaints = complaints.filter(crime_type=crime_filter)
        
    context = {
        'complaints': complaints,
        'status_choices': Complaint.STATUS_CHOICES,
        'crime_choices': Complaint.CRIME_CHOICES,
        'status_filter': status_filter,
        'crime_filter': crime_filter,
    }
    return render(request, 'cyber_admin/complaint_list.html', context)

@staff_member_required
def admin_complaint_detail(request, complaint_id):
    complaint = get_object_or_404(Complaint, complaint_id=complaint_id)
    evidences = complaint.evidences.all()
    officers = User.objects.filter(profile__role='officer')
    history = complaint.history.all().order_by('-created_at')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'assign_officer':
            officer_id = request.POST.get('assigned_officer')
            if officer_id:
                officer = get_object_or_404(User, id=officer_id)
                complaint.assigned_officer = officer
                complaint.status = 'assigned'
                complaint.save()
                
                # History log
                ComplaintHistory.objects.create(
                    complaint=complaint,
                    status='assigned',
                    notes=f"Assigned to officer: {officer.username}",
                    updated_by=request.user
                )
                
                # Notify officer
                Notification.objects.create(
                    user=officer,
                    complaint=complaint,
                    message=f"Assignment: Case {complaint.complaint_id} has been assigned to you."
                )
                
                # Notify complainant
                Notification.objects.create(
                    user=complaint.user,
                    complaint=complaint,
                    message=f"Assignment: Your case ({complaint.complaint_id}) is assigned to Officer {officer.first_name} {officer.last_name}."
                )
                
                messages.success(request, f"Case successfully assigned to Officer {officer.username}.")
                
        else:
            new_status = request.POST.get('status')
            status_notes = request.POST.get('status_notes')
            
            old_status = complaint.status
            complaint.status = new_status
            complaint.status_notes = status_notes
            complaint.save()
            
            ComplaintHistory.objects.create(
                complaint=complaint,
                status=new_status,
                notes=status_notes,
                updated_by=request.user
            )
            
            if old_status != new_status:
                status_display = dict(Complaint.STATUS_CHOICES).get(new_status, new_status)
                Notification.objects.create(
                    user=complaint.user,
                    complaint=complaint,
                    message=f"Complaint status updated: Your case ({complaint.complaint_id}) is now '{status_display}'."
                )
                
            messages.success(request, f"Complaint {complaint.complaint_id} updated successfully.")
            
        return redirect('admin_complaint_detail', complaint_id=complaint.complaint_id)
        
    context = {
        'complaint': complaint,
        'evidences': evidences,
        'status_choices': Complaint.STATUS_CHOICES,
        'officers': officers,
        'history': history,
    }
    return render(request, 'cyber_admin/complaint_detail.html', context)

@login_required
def toggle_evidence_verification(request, evidence_id):
    evidence = get_object_or_404(Evidence, id=evidence_id)
    is_officer = hasattr(request.user, 'profile') and request.user.profile.role == 'officer' and evidence.complaint.assigned_officer == request.user
    if not (request.user.is_staff or request.user.is_superuser or is_officer):
        messages.error(request, "Access denied.")
        return redirect('home')
        
    evidence.is_verified = not evidence.is_verified
    evidence.save()
    
    if evidence.is_verified:
        Notification.objects.create(
            user=evidence.complaint.user,
            complaint=evidence.complaint,
            message=f"Evidence verification: File '{evidence.file_name}' for complaint {evidence.complaint.complaint_id} has been verified."
        )
    
    messages.success(request, f"Evidence file verification state updated.")
    next_page = request.GET.get('next')
    if next_page == 'officer':
        return redirect('officer_complaint_detail', complaint_id=evidence.complaint.complaint_id)
    return redirect('admin_complaint_detail', complaint_id=evidence.complaint.complaint_id)

@staff_member_required
def admin_feedback_report(request):
    feedbacks = Feedback.objects.all().order_by('-created_at')
    avg_rating = feedbacks.aggregate(Avg('rating'))['rating__avg'] or 0
    rating_counts = feedbacks.values('rating').annotate(count=Count('rating'))
    
    counts_dict = {i: 0 for i in range(1, 6)}
    for r in rating_counts:
        counts_dict[r['rating']] = r['count']
        
    total_feedbacks = feedbacks.count()
    rating_distribution = []
    for i in range(5, 0, -1):
        count = counts_dict[i]
        percentage = (count / total_feedbacks * 100) if total_feedbacks > 0 else 0
        rating_distribution.append({
            'stars': i,
            'count': count,
            'percentage': percentage,
        })
        
    context = {
        'feedbacks': feedbacks,
        'avg_rating': round(avg_rating, 2),
        'rating_distribution': rating_distribution,
        'total_feedbacks': total_feedbacks,
    }
    return render(request, 'cyber_admin/feedback_list.html', context)

@staff_member_required
def admin_user_list(request):
    users = User.objects.filter(is_superuser=False).order_by('-date_joined')
    q = request.GET.get('q')
    if q:
        users = users.filter(username__icontains=q) | users.filter(email__icontains=q)
    return render(request, 'cyber_admin/user_list.html', {'users': users, 'q': q})

@staff_member_required
def admin_user_toggle(request, user_id):
    u = get_object_or_404(User, id=user_id)
    u.is_active = not u.is_active
    u.save()
    messages.success(request, f"Activation status for user {u.username} has been toggled.")
    return redirect('admin_user_list')

@staff_member_required
def admin_category_list(request):
    categories = CrimeCategory.objects.all().order_by('name')
    return render(request, 'cyber_admin/category_list.html', {'categories': categories})

@staff_member_required
def admin_category_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        description = request.POST.get('description')
        CrimeCategory.objects.create(name=name, code=code, description=description)
        messages.success(request, "Crime Category added successfully.")
        return redirect('admin_category_list')
    return render(request, 'cyber_admin/category_form.html')

@staff_member_required
def admin_category_edit(request, category_id):
    category = get_object_or_404(CrimeCategory, id=category_id)
    if request.method == 'POST':
        category.name = request.POST.get('name')
        category.code = request.POST.get('code')
        category.description = request.POST.get('description')
        category.save()
        messages.success(request, "Crime Category updated.")
        return redirect('admin_category_list')
    return render(request, 'cyber_admin/category_form.html', {'category': category})

@staff_member_required
def admin_category_toggle(request, category_id):
    category = get_object_or_404(CrimeCategory, id=category_id)
    category.is_active = not category.is_active
    category.save()
    messages.success(request, "Crime Category status updated.")
    return redirect('admin_category_list')

@staff_member_required
def admin_officer_list(request):
    officers = User.objects.filter(profile__role='officer').order_by('-date_joined')
    return render(request, 'cyber_admin/officer_list.html', {'officers': officers})

@staff_member_required
def admin_officer_add(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'cyber_admin/officer_form.html')
            
        user = User.objects.create_user(username=username, email=email, password=password, first_name=first_name, last_name=last_name)
        profile = user.profile
        profile.role = 'officer'
        profile.save()
        
        messages.success(request, f"Officer {username} registered successfully.")
        return redirect('admin_officer_list')
    return render(request, 'cyber_admin/officer_form.html')

@staff_member_required
def admin_officer_edit(request, user_id):
    officer = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        officer.first_name = request.POST.get('first_name')
        officer.last_name = request.POST.get('last_name')
        officer.email = request.POST.get('email')
        officer.save()
        messages.success(request, f"Officer {officer.username} info updated.")
        return redirect('admin_officer_list')
    return render(request, 'cyber_admin/officer_form.html', {'officer': officer})

@staff_member_required
def admin_officer_toggle(request, user_id):
    officer = get_object_or_404(User, id=user_id)
    officer.is_active = not officer.is_active
    officer.save()
    messages.success(request, f"Officer activation status updated.")
    return redirect('admin_officer_list')

@staff_member_required
def admin_reports(request):
    import csv
    from datetime import datetime
    from django.http import HttpResponse
    from django.db import models

    # Base Queryset
    complaints = Complaint.objects.all().order_by('-created_at')
    
    # Get filters
    crime_type = request.GET.get('crime_type', '')
    status = request.GET.get('status', '')
    start_date_str = request.GET.get('start_date', '')
    end_date_str = request.GET.get('end_date', '')
    
    # Apply filters
    if crime_type and crime_type != 'all':
        complaints = complaints.filter(crime_type=crime_type)
        
    if status and status != 'all':
        if status == 'pending':
            complaints = complaints.filter(status__in=['submitted', 'under_review', 'assigned', 'investigation'])
        elif status == 'resolved_closed':
            complaints = complaints.filter(status__in=['resolved', 'closed'])
        else:
            complaints = complaints.filter(status=status)
            
    if start_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
            complaints = complaints.filter(created_at__gte=start_date)
        except ValueError:
            pass
            
    if end_date_str:
        try:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').replace(hour=23, minute=59, second=59)
            complaints = complaints.filter(created_at__lte=end_date)
        except ValueError:
            pass
            
    # Calculate stats for the current selection
    total_count = complaints.count()
    total_loss = complaints.aggregate(models.Sum('financial_loss'))['financial_loss__sum'] or 0
    
    # Export options
    export_type = request.GET.get('export', '')
    if export_type == 'print':
        crime_map = dict(Complaint.CRIME_CHOICES)
        status_map = dict(Complaint.STATUS_CHOICES)
        
        # Breakdown statistics of current results
        breakdown_category = list(complaints.values('crime_type').annotate(count=Count('id')))
        breakdown_status = list(complaints.values('status').annotate(count=Count('id')))
        
        context = {
            'complaints': complaints,
            'total_count': total_count,
            'total_loss': total_loss,
            'generated_at': datetime.now(),
            'generated_by': request.user,
            'filters': {
                'crime_type': crime_map.get(crime_type, 'All Categories') if crime_type else 'All Categories',
                'status': 'Pending (Active)' if status == 'pending' else ('Resolved/Closed' if status == 'resolved_closed' else (status_map.get(status, 'All Statuses') if status else 'All Statuses')),
                'start_date': start_date_str or 'Earliest',
                'end_date': end_date_str or 'Latest',
            },
            'breakdown_category': [{'name': crime_map.get(item['crime_type'], item['crime_type']), 'count': item['count']} for item in breakdown_category],
            'breakdown_status': [{'name': status_map.get(item['status'], item['status']), 'count': item['count']} for item in breakdown_status],
        }
        return render(request, 'cyber_admin/print_report.html', context)
        
    # Default Dashboard stats (for visual representation)
    category_data = list(Complaint.objects.values('crime_type').annotate(count=Count('id')))
    crime_map = dict(Complaint.CRIME_CHOICES)
    category_report = [{'name': crime_map.get(item['crime_type'], item['crime_type']), 'count': item['count']} for item in category_data]
    
    status_data = list(Complaint.objects.values('status').annotate(count=Count('id')))
    status_map = dict(Complaint.STATUS_CHOICES)
    status_report = [{'name': status_map.get(item['status'], item['status']), 'count': item['count']} for item in status_data]
    
    date_data = list(Complaint.objects.values('created_at__date').annotate(count=Count('id')).order_by('-created_at__date')[:10])
    date_report = [{'date': item['created_at__date'], 'count': item['count']} for item in date_data]
    
    context = {
        'complaints': complaints[:50],
        'total_count': total_count,
        'total_loss': total_loss,
        'category_report': category_report,
        'status_report': status_report,
        'date_report': date_report,
        'crime_choices': Complaint.CRIME_CHOICES,
        'status_choices': Complaint.STATUS_CHOICES,
        'selected_crime_type': crime_type,
        'selected_status': status,
        'selected_start_date': start_date_str,
        'selected_end_date': end_date_str,
    }
    return render(request, 'cyber_admin/reports.html', context)

@staff_member_required
def admin_monitoring(request):
    logs = ComplaintHistory.objects.all().order_by('-created_at')[:50]
    return render(request, 'cyber_admin/monitoring.html', {'logs': logs})
