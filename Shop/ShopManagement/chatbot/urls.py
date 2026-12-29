from django.urls import path
from .booking import BookingList, BookingCancel
from .views import ChatView, ItemList

urlpatterns = [
    path('chat/', ChatView.as_view()),
    path('bookings/', BookingList.as_view()),
    path('bookings/<int:pk>/', BookingCancel.as_view()),
    path('items/', ItemList.as_view()),
]