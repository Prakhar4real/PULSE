from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Report, Bulletin, FAQ, Profile # <-- Added Profile

# --- Inline Profile Admin ---
# This allows us to edit the Profile (phone number) directly
# from the User's admin page.
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'

# --- Extend the User Admin ---
# Define a new User admin that includes the Profile inline
class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)

# Re-register UserAdmin (this replaces the default User admin)
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


# --- Report Admin ---
class ReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'author', 'created_at', 'feedback_rating') # Added rating
    list_filter = ('status', 'feedback_rating') # Added rating filter
    search_fields = ('title', 'description')
    
    fieldsets = (
        ('Core Details', {
            'fields': ('title', 'description', 'location_text', 'author', 'latitude', 'longitude')
        }),
        ('Photos', {
            'fields': ('photo_before', 'photo_after')
        }),
        ('Management', {
            'fields': ('status',)
        }),
        # --- NEW: Show feedback fields in admin ---
        ('Feedback (Read Only)', {
            'fields': ('feedback_rating', 'feedback_comment'),
            # Make these read-only for admin to prevent accidental changes
            'classes': ('collapse',), # Optional: hide by default
        }),
    )
    # Make feedback fields read-only
    readonly_fields = ('feedback_rating', 'feedback_comment')


# --- Register Other Models ---
admin.site.register(Report, ReportAdmin)
admin.site.register(Bulletin)
admin.site.register(FAQ)

# Note: We don't need to register Profile separately now,
# because it's included 'inline' with the User.