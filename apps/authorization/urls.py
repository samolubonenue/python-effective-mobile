from django.urls import path
from .views import (
    RoleListCreateView, RoleDetailView,
    BusinessElementListView,
    AccessRuleListCreateView, AccessRuleDetailView,
    UserListView
)

urlpatterns = [
    path('roles/', RoleListCreateView.as_view(), name='role-list'),
    path('roles/<int:pk>/', RoleDetailView.as_view(), name='role-detail'),
    path('elements/', BusinessElementListView.as_view(), name='element-list'),
    path('rules/', AccessRuleListCreateView.as_view(), name='rule-list'),
    path('rules/<int:pk>/', AccessRuleDetailView.as_view(), name='rule-detail'),
    path('users/', UserListView.as_view(), name='user-list'),
]
