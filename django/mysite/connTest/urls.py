"""URL routing for connTest app."""
from django.urls import path
from . import views

urlpatterns = [
    # Legacy endpoints (maintain backward compatibility)
    path('', views.index, name='index'),
    path('get_rand_movies/', views.get_rand_movies, name='get_rand_movies'),
    path('get_this_movie/', views.get_this_movie, name='get_this_movie'),
    path('post_st_movies/', views.post_st_movies, name='post_st_movies'),
    path('post_of_movies/', views.post_of_movies, name='post_of_movies'),

    # Recommendation History API
    path('api/recommend/record/', views.record_recommendation, name='record_recommendation'),
    path('api/history/recommend/', views.get_recommendation_history, name='get_recommendation_history'),
]
