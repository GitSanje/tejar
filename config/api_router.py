from django.conf import settings
from rest_framework.routers import DefaultRouter
from rest_framework.routers import SimpleRouter
from django.urls import path, include

from apps.account.views import AddressViewSet, LoginView, LogoutView, RefreshView, UserViewSet

router = DefaultRouter() if settings.DEBUG else SimpleRouter()


router.register("addresses", AddressViewSet, basename="address")
router.register("users", UserViewSet, basename="user")


app_name = "api"
urlpatterns = [
    path("", include(router.urls)),

    # Auth endpoints
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/refresh/", RefreshView.as_view(), name="refresh"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
]