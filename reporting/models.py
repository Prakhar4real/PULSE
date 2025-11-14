from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save, pre_save # Keep pre_save
from django.dispatch import receiver
from django.conf import settings
from twilio.rest import Client

# --- Report Model (no changes) ---
class Report(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField()
    location_text = models.CharField(max_length=255, help_text="e.g., 'Near Galgotias College, Block A'")
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    photo_before = models.ImageField(upload_to='reports/before/')
    photo_after = models.ImageField(upload_to='reports/after/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    feedback_rating = models.IntegerField(null=True, blank=True)
    feedback_comment = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} ({self.status})"

# --- Bulletin Model (no changes) ---
class Bulletin(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    published_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

# --- FAQ Model (no changes) ---
class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    def __str__(self): return self.question

# --- Profile Model (no changes) ---
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True)
    def __str__(self): return f"{self.user.username}'s Profile"

# --- Profile Signals (no changes) ---
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created: Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    # Check if profile exists before trying to save
    # This prevents errors if the user object is saved
    # before the profile is created by the other signal
    if hasattr(instance, 'profile'):
        instance.profile.save()


# --- UPDATED: Signal for "Resolved" SMS ---
@receiver(pre_save, sender=Report)
def send_resolved_sms_notification(sender, instance, **kwargs):
    if not instance.pk: return
    try:
        old_report = Report.objects.get(pk=instance.pk)
    except Report.DoesNotExist: return

    # Check if status *changed* to Resolved
    if old_report.status != 'Resolved' and instance.status == 'Resolved':
        try:
            # Check if the author still exists and has a profile
            if hasattr(instance.author, 'profile'):
                user_phone_number = instance.author.profile.phone_number
                if user_phone_number:

                    # --- NEW FORMATTING CHECK ---
                    formatted_number = user_phone_number.strip()
                    if not formatted_number.startswith('+'):
                        if len(formatted_number) == 10:
                            formatted_number = '+91' + formatted_number
                        else:
                            raise ValueError("Invalid phone number format for Twilio (Resolved SMS).")
                    # --- END FORMATTING CHECK ---

                    client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
                    message_body = (
                        f"Resolved: Your PULSE report '{instance.title}' is complete! "
                        f"Log in to see the 'After' photo & give feedback." # Shortened
                    )
                    message = client.messages.create(
                        body=message_body,
                        from_=settings.TWILIO_PHONE_NUMBER,
                        to=formatted_number # Use formatted number
                    )
                    print(f"Sent 'Resolved' SMS to {formatted_number}")

        except Exception as e:
            print(f"--- ERROR: FAILED TO SEND 'Resolved' SMS ---")
            print(f"Error was: {e}")