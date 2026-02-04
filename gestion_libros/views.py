from django.shortcuts import render
from django.views import View
import requests
from gestion_libros.models import Book, List

# Create your views here.
class BooksView(View): # View to handle book display
    def get(self, request): # Handle GET requests
        return render(request,'books.html') # Render the books template
    
def home(request):
    context = {}
    if request.user.is_authenticated:
        # Solo buscamos las listas si el usuario está logueado
        context['listas'] = List.objects.filter(user=request.user)
    
    # También podemos pasar libros globales
    context['libros_globales'] = Book.objects.all()[:10]
    
    return render(request, 'home.html', context)

def mis_listas(request):
    # Aquí se mostrarían las listas del usuario logueado
    listas_del_usuario = List.objects.filter(user=request.user) # Filtramos las listas por el usuario logueado
    return render(request, 'mis_listas.html', {'listas': listas_del_usuario})

def buscar_libros_api(query):
    url = f"https://www.googleapis.com/books/v1/volumes?q={query}&maxResults=5"
    response = requests.get(url)
    
    if response.status_code == 200:
        datos = response.json()
        libros_encontrados = []
        
        for item in datos.get('items', []):
            info = item.get('volumeInfo', {})
            libro = {
                'titulo': info.get('title'),
                'autores': ", ".join(info.get('authors', ['Desconocido'])),
                'descripcion': info.get('description', 'Sin descripción'),
                'portada': info.get('imageLinks', {}).get('thumbnail'),
                'editorial': info.get('publisher', 'Desconocida'),
            }
            libros_encontrados.append(libro)
        return libros_encontrados
    return []

def buscador(request):
    query = request.GET.get('q') # Cogemos lo que el usuario escribe en el input
    resultados = []
    if query:
        resultados = buscar_libros_api(query)
    
    return render(request, 'buscador.html', {'resultados': resultados, 'query': query})