
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('accounts/', include('accounts.urls')),
    path('members/', include('members.urls')),
    path('programs/', include('programs.urls')),
    path('schedules/', include('schedules.urls')),
    path('reservations/', include('reservations.urls')),
    path('trainers/', include('trainers.urls')),
    path('attendance/', include('attendance.urls')),
    path('progress/', include('progress.urls')),
    path('api/', include('core.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
