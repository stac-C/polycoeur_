from django.urls import path
from . import views
from . import views_notification
from . import views_dashboard_clean as views_dashboard

app_name = 'articles'

urlpatterns = [
    path('', views.ArticleListView.as_view(), name='article_list'),
    path('category/<slug:category_slug>/', views.CategoryArticleListView.as_view(), name='category_article_list'),
    path('article/<slug:article_slug>/', views.ArticleDetailView.as_view(), name='article_detail'),
    path('article/<slug:article_slug>/like/', views.like_article, name='article_like'),
    # Newsletter subscription
    path('subscribe/', views.subscribe_newsletter, name='subscribe'),
    path('subscribe/confirm/<str:token>/', views.subscribe_confirm, name='subscribe_confirm'),
    path('subscribe/success/', views.subscribe_success, name='subscribe_success'),
    # submissions
    path('submit/', views.submit_article, name='submit_article'),
    path('my-submissions/', views.submission_list, name='submission_list'),
    # admin review
    path('admin/pending/', views.AdminPendingList.as_view(), name='admin_pending'),
    path('admin/preview/<int:pk>/', views.admin_preview, name='admin_preview'),
    path('admin/export-database/', views.export_database, name='export_database'),
    path('admin/approve/<int:pk>/', views.admin_approve, name='admin_approve'),
    path('admin/reject/<int:pk>/', views.admin_reject, name='admin_reject'),
    # Dashboards
    path('user-dashboard/', views_dashboard.user_dashboard, name='user_dashboard'),
    path('user-dashboard/data/', views_dashboard.user_dashboard_data, name='user_dashboard_data'),
    path('user-dashboard/metrics/', views_dashboard.user_dashboard_metrics, name='user_dashboard_metrics'),
    path('admin-dashboard/', views_dashboard.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/data/', views_dashboard.admin_dashboard_data, name='admin_dashboard_data'),
    path('admin-dashboard/refresh/', views_dashboard.admin_dashboard_refresh, name='admin_dashboard_refresh'),
    path('admin-dashboard/metrics/', views_dashboard.admin_dashboard_metrics, name='admin_dashboard_metrics'),
    path('admin-dashboard/metrics/period/', views_dashboard.admin_dashboard_metrics_period, name='admin_dashboard_metrics_period'),
    # Notifications
    path('notifications/', views_notification.notification_list, name='notifications'),
    path('notifications/mark-read/<int:pk>/', views_notification.mark_notification_read, name='mark_notification_read'),
    path('notifications/mark-all-read/', views_notification.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('notifications/unread-count/', views_notification.unread_count, name='notifications_unread_count'),
]