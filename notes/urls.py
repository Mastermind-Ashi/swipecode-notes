from django.urls import path
from . import views

urlpatterns = [
    # =========================
    # HOME PAGE
    # =========================
    path('', views.home, name='home'),

    # =========================
    # SUBJECTS LIST PAGE
    # =========================
    path('subjects/', views.subject_list, name='subject_list'),

    # =========================
    # NOTES UNDER A SUBJECT
    # =========================
    path('subject/<int:id>/', views.subject_notes, name='subject_notes'),

    # =========================
    # SINGLE NOTE DETAIL PAGE
    # =========================
    path('note/<int:id>/', views.note_detail, name='note_detail'),

    # =========================
    # PDF DOWNLOAD
    # =========================
    path('note/<int:id>/pdf/', views.download_pdf, name='download_pdf'),

    # =========================
    # SEARCH NOTES SYSTEM
    # =========================
    path('search/', views.search_notes, name='search_notes'),
]