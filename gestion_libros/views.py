from django.shortcuts import redirect, render
from django.views import View
import requests
from gestion_libros.models import Autor, Book, Genre, List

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


def gestionar_favoritos(request):
    # add favorito
    if request.method=='POST':
        # extraer datos del formulario
        accion = request.POST.get('action')
            
        titulo = request.POST.get('titulo')
        autor = request.POST.get('autor')
        num_paginas = request.POST.get('num_paginas')
        genre = request.POST.get('genre')
        if accion == 'action_add':
            # 2. Lógica "Get or Create" para el Autor
            # Esto evita que si añades dos libros del mismo autor, se cree el autor dos veces
            autor_obj, _ = Autor.objects.get_or_create(name=autor)

            # 3. Lógica "Get or Create" para el Libro
            # Buscamos un género por defecto o el primero que encuentres
            genero_defecto, _ = Genre.objects.get_or_create(name="Ficción")

            libro_obj, _ = Book.objects.get_or_create(
                title=titulo,
                author=autor_obj,
                defaults={
                    'genre': genero_defecto,
                    'number_pages': 0  # Dato temporal si no lo tienes de la API
                }
            )

            # 4. Buscamos la lista FAVORITOS de este usuario
            lista_favs, _ = List.objects.get_or_create(
                user=request.user,
                tipo='FAVORITES',
                defaults={'name': 'Mis Favoritos', 'description': 'Libros que me encantan'}
            )
            # 5. Metemos el libro en la lista (Many-to-Many)
            lista_favs.books.add(libro_obj)

            return redirect('buscador')
        if accion == 'action_delete':
            lista_favs,_ = List.objects.get_or_create(user=request.user, tipo = 'FAVORITES') # ponemos el ,_ pq el metogo get or create de python devuelve una tupla conn un booleano q no queremos
            libro_borrar = Book.objects.filter(title=titulo).first()
            lista_favs.books.remove(libro_borrar)
            return redirect('lista_favoritos')

    # listar favoritos
    if request.method=='GET':
        lista_obj = List.objects.filter(user=request.user, tipo='FAVORITES').first()
        libros_guardados = lista_obj.books.all() if lista_obj else []

        return render(request, 'lista_favoritos.html', {'libros': libros_guardados})

    

    
    return redirect('losmuertos')