from django.urls import include, path
from rest_framework import routers
from .views import WalletViewSet, transfer

router = routers.DefaultRouter()
router.register(r'wallets', WalletViewSet, basename='wallet')

# Wire up our API using automatic URL routing.
# Additionally, we include login URLs for the browsable API.
urlpatterns = [
    path("transfer", transfer),
    path("", include(router.urls)),
]