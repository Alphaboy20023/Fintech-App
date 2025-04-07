from django.urls import path


from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView
)

from .views import RegisterView, TransactionView, BalanceView, FeedView



urlpatterns = [
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('api/register/', RegisterView.as_view(), name='sign_up'),
    path('api/transaction/', TransactionView.as_view(), name='transaction'),
    path('api/balance/', BalanceView.as_view(), name='balance'),
    path('api/feeds/', FeedView.as_view(), name='feeds'),

]