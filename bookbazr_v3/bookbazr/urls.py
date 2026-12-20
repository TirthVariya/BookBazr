from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("marketplace.urls")),
]

# Serves uploaded media only when DEBUG=1; use a real web server/CDN in production.
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
