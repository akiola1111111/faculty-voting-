from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.simple_login, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('voting/', views.voting, name='voting'),
    path('candidate/<int:voting_id>/', views.candidate, name='candidate'),
    path('vote/<int:voting_id>/<int:candidate_id>/', views.vote, name='vote'),
    path('results/<int:voting_id>/', views.results, name='results'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)