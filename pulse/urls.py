from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Customize the Admin Site Titles
admin.site.site_header = "PULSE ADMINISTRATION"  # Main header text
admin.site.site_title = "PULSE Admin Portal "     # Browser tab title
admin.site.index_title = "Welcome Admin" # Text above app list

urlpatterns = [
    path('admin/', admin.site.urls),

    # This is the important line!
    # It tells Django to send homepage requests to 'reporting.urls'
    path('', include('reporting.urls')),
]

# This helper serves your uploaded photos
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)