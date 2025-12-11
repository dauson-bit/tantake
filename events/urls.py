from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterUserView,
    login_view,
    check_phone_view,
    check_email_view,
    google_login_view,
    CategoryViewSet,
    EventHostingViewSet,
    BookTicketViewSet,
)

router = DefaultRouter()
router.register(r'api/categories', CategoryViewSet, basename='category')
router.register(r'api/events', EventHostingViewSet, basename='event')
router.register(r'api/bookings', BookTicketViewSet, basename='booking')

urlpatterns = [
    path('api/register/', RegisterUserView.as_view(), name='register'),
    path('api/login/', login_view, name='login'),
    path('api/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/check-phone/', check_phone_view, name='check_phone'),
    path('api/check-email/', check_email_view, name='check_email'),
    path('api/auth/google/', google_login_view, name='google_login'),
    path('', include(router.urls)),
]
