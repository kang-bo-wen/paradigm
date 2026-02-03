from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    # Posts
    path('community/<int:community_id>/', views.post_list, name='list'),
    path('create/<int:community_id>/', views.create_post, name='create'),
    path('<int:post_id>/', views.post_detail, name='detail'),
    path('<int:post_id>/edit/', views.edit_post, name='edit'),
    path('<int:post_id>/delete/', views.delete_post, name='delete'),

    # Post feedback
    path('<int:post_id>/feedback/', views.add_feedback, name='add_feedback'),
    path('<int:post_id>/remove-feedback/', views.remove_feedback, name='remove_feedback'),

    # Discussions
    path('community/<int:community_id>/discussions/', views.discussion_list, name='discussion_list'),
    path('discussion/<int:discussion_id>/', views.discussion_detail, name='discussion_detail'),
    path('community/<int:community_id>/create-discussion/', views.create_discussion, name='create_discussion'),
]
