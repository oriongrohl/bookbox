from django.urls import include, path
from gestion_libros import views

# Create an instance of the view class
book_box = views.BooksView()

# Define the URL patterns
urlpatterns = [
    
    path('accounts/', include('django.contrib.auth.urls')),
    
]
