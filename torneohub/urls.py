from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('torneos.urls')), 
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler400 = 'torneos.views.mi_error_400'
handler403 = 'torneos.views.mi_error_403'
handler404 = 'torneos.views.mi_error_404'
handler500 = 'torneos.views.mi_error_500'
