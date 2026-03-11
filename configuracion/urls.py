"""
URL configuration for configuracion project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView, LogoutView

from gestion_libros import views
from gestion_libros.views import buscador, gestionar_favoritos

urlpatterns = [
    path('admin/', admin.site.urls),
    path('gestion_libros/', include('gestion_libros.urls')), # Include URLs from gestion
    # libros app
    # login y logout
    path('login/', LoginView.as_view(), name= 'login'),
    path('logout/', LogoutView.as_view(), name= 'logout'),
    #buscador
    path('home/', views.buscador, name='buscador'),
    path('',  LoginView.as_view(), name= 'login'),
    path('buscador/', buscador, name='buscador'),
    path('lista_favoritos/', views.gestionar_favoritos, name='lista_favoritos'),
    path('gestionar_favoritos/', views.gestionar_favoritos, name='gestionar_favoritos'),
    path('actualizar_estado/<int:libro_id>/', views.actualizar_estado_libro, name='actualizar_estado_libro'),
]
