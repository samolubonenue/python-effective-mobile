from django.urls import path, include

urlpatterns = [
    path('api/auth/', include('apps.authentication.urls')),
    path('api/users/', include('apps.users.urls')),
    path('api/admin/', include('apps.authorization.urls')),
    path('api/', include('apps.mock_business.urls')),
]
