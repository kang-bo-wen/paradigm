from django.urls import path
from . import views

app_name = 'friends'

urlpatterns = [
    # Friend requests
    path('search/', views.search_users, name='search_users'),
    path('send-request/<int:user_id>/', views.send_friend_request, name='send_request'),
    path('accept-request/<int:request_id>/', views.accept_friend_request, name='accept_request'),
    path('reject-request/<int:request_id>/', views.reject_friend_request, name='reject_request'),
    path('requests/', views.friend_requests, name='requests'),

    # Friends list
    path('list/', views.friends_list, name='list'),
    path('remove/<int:user_id>/', views.remove_friend, name='remove_friend'),

    # Private messages
    path('messages/', views.messages_list, name='messages'),
    path('messages/<int:user_id>/', views.conversation, name='conversation'),
    path('messages/send/<int:user_id>/', views.send_message, name='send_message'),
    path('messages/delete/<int:message_id>/', views.delete_message, name='delete_message'),
    path('messages/recall/<int:message_id>/', views.recall_message, name='recall_message'),
]
