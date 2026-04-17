from django.urls import path
from .views import RoutePlanView

urlpatterns = [
    path('plan/', RoutePlanView.as_view(), name='plan_route'),
]
