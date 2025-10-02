from django.urls import path
from . import views

urlpatterns = [
    path('', views.Home, name='Home_url'),
    path('randomlly/', views.Randomlly_Posts, name='Randomlly_Posts'),
    path('like/<int:post_id>/', views.like_post, name='like_post'),
    path('comment/<int:post_id>/', views.comment_post, name='comment_post'),
    path('profile/', views.User_Profile, name='user_profile'),
    path('user-page/<int:user_id>/', views.Users_Page, name='users_page'),

    # path('profiletemp/', views.Temp_Profile, name='temp_profile'),
    path('post/<int:post_id>/', views.view_post, name='view_post'),
    path('start-viewing/<int:post_id>/', views.start_viewing_post, name='start_viewing_post'),
    path('stop-viewing/<int:post_id>/', views.stop_viewing_post, name='stop_viewing_post'),
    path('record-view/<int:post_id>/', views.record_view, name='record_view'),
    
    path('signup/', views.Signup, name='Signup'),
    path('login/', views.Login, name='Login'),
    path('logout/', views.Logout, name='Logout'),
]
