from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('assessments.urls')),
  # Prefix all app URLs with "api/"
  path('api/analytics/', include('assessments.analytics_urls')),
]
