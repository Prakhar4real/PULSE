from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm, ReportForm, FeedbackForm
from .models import Report, Bulletin, FAQ
from django.core.serializers import serialize
from django.conf import settings
from twilio.rest import Client

# --- Homepage (no change) ---
def home_view(request):
    all_mappable_reports = Report.objects.exclude(latitude__isnull=True).exclude(longitude__isnull=True)
    if request.user.is_authenticated:
        reports_for_map = all_mappable_reports.filter(author=request.user)
    else:
        reports_for_map = all_mappable_reports
    
    all_reports_stats_query = Report.objects.all()
    stats = {
        'total': all_reports_stats_query.count(),
        'pending': all_reports_stats_query.filter(status='Pending').count(),
        'in_progress': all_reports_stats_query.filter(status='In Progress').count(),
        'resolved': all_reports_stats_query.filter(status='Resolved').count(),
    }
    
    reports_json = serialize('json', reports_for_map, fields=('title', 'status', 'latitude', 'longitude', 'pk'))

    context = {
        'stats': stats,
        'reports_json': reports_json,
    }
    return render(request, 'home.html', context)

# --- Authentication Views (no change) ---
def signup_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'signup.html', {'form': form})

def custom_logout_view(request):
    logout(request)
    return redirect('home')

# --- Core App Views ---

# --- UPDATED submit_report_view (SMS Logic) ---
@login_required
def submit_report_view(request):
    if request.method == 'POST':
        form = ReportForm(request.POST, request.FILES) 
        if form.is_valid():
            report = form.save(commit=False)
            report.author = request.user
            report.save()

            # --- UPDATED SMS SENDING LOGIC ---
            try:
                user_phone_number = request.user.profile.phone_number
                
                # Check if the number exists and format it correctly
                if user_phone_number:
                    
                    # --- NEW FORMATTING CHECK ---
                    # Ensure it starts with '+' for Twilio
                    formatted_number = user_phone_number.strip() # Remove spaces
                    if not formatted_number.startswith('+'):
                        # Assuming Indian numbers if no '+'
                        if len(formatted_number) == 10: 
                            formatted_number = '+91' + formatted_number
                        else:
                            # If it's not 10 digits and no '+', we can't be sure, skip SMS
                             raise ValueError("Invalid phone number format for Twilio.") 
                    # --- END FORMATTING CHECK ---

                    client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
                    message_body = (
                        f"Thank you for your PULSE report! "
                        f"We received: '{report.title}'. "
                        f"Update soon." # Shortened for SMS
                    )
                    
                    message = client.messages.create(
                        body=message_body,
                        from_=settings.TWILIO_PHONE_NUMBER, 
                        to=formatted_number # Use the potentially corrected number
                    )
                    
                    print(f"SMS sent successfully to {formatted_number}! SID: {message.sid}")

            except Exception as e:
                print(f"--- ERROR: FAILED TO SEND SMS ---")
                print(f"Error was: {e}")
            # --- END OF UPDATED SMS LOGIC ---

            return redirect('home')
    else:
        form = ReportForm()
    return render(request, 'submit_report.html', {'form': form})
# --- END OF UPDATED VIEW ---


# --- report_detail_view (no change) ---
def report_detail_view(request, pk):
    report = Report.objects.get(id=pk)
    if request.method == 'POST':
        if request.user == report.author and 'feedback_rating' in request.POST:
            form = FeedbackForm(request.POST, instance=report)
            if form.is_valid():
                form.save()
                return redirect('report_detail', pk=pk)
        else:
            form = FeedbackForm(instance=report)
    else:
        form = FeedbackForm(instance=report)
    
    context = { 'report': report, 'feedback_form': form }
    return render(request, 'report_detail.html', context)

# --- community_info_view (no change) ---
def community_info_view(request):
    all_faqs = FAQ.objects.all()
    all_bulletins = Bulletin.objects.order_by('-published_at')
    context = { 'faqs': all_faqs, 'bulletins': all_bulletins }
    return render(request, 'community_info.html', context)