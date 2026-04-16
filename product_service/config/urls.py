from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

def health_check(request):
    return JsonResponse({'status': 'healthy', 'service': 'product_service'})

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('modules.catalog.presentation.api.urls')),
    path('health/', health_check, name='health'),
]