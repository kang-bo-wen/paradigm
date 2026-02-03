from django.urls import path
from . import views

app_name = 'communities'

urlpatterns = [
    # Community browsing
    path('', views.community_list, name='list'),
    path('my/', views.my_communities, name='my_communities'),
    path('create/', views.create_community, name='create'),

    # Community details
    path('<int:community_id>/', views.community_detail, name='detail'),
    path('<int:community_id>/edit/', views.edit_community, name='edit'),
    path('<int:community_id>/delete/', views.delete_community, name='delete'),

    # Community membership
    path('<int:community_id>/join/', views.join_community, name='join'),
    path('<int:community_id>/leave/', views.leave_community, name='leave'),
    path('<int:community_id>/requests/', views.join_requests, name='join_requests'),
    path('<int:community_id>/approve/<int:request_id>/', views.approve_request, name='approve_request'),
    path('<int:community_id>/reject/<int:request_id>/', views.reject_request, name='reject_request'),

    # Community management
    path('<int:community_id>/members/', views.community_members, name='members'),
    path('<int:community_id>/add-admin/<int:user_id>/', views.add_admin, name='add_admin'),
    path('<int:community_id>/remove-admin/<int:user_id>/', views.remove_admin, name='remove_admin'),
]
