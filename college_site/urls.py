from django.contrib import admin
from django.urls import path, include

# 👇 добавь это
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("students.urls")),
    path("students/", include("students.urls")),
    
]

# 👇 обязательно для загрузки изображений (только в DEBUG=True)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)