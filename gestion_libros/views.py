from django.http import HttpResponse
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views import View
import requests
import urllib.parse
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

# def buscar_libros_api(query, page=1):
#     query_encoded = urllib.parse.quote(query)
#     # Buscamos en OpenLibrary (limitacion mas corta q co la api de google pq está carga mas pesada)
#     url = f"https://openlibrary.org/search.json?q={query_encoded}&limit=6&page={page}"
    
#     try:
#         response = requests.get(url, timeout=20) # hay que subirles a 10 segundos pq va MUY lento
#         if response.status_code == 200:
#             datos = response.json()
#             libros_encontrados = []
            
#             for doc in datos.get('docs', []):
#                 # Intentamos pillar el ID de la portada
#                 cover_id = doc.get('cover_i')
#                 if cover_id:
#                     portada = f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"
#                 else:
#                     # Si no hay ID, probamos con el primer ISBN que encontre
#                     isbn_list = doc.get('isbn', [])
#                     if isbn_list:
#                         portada = f"https://covers.openlibrary.org/b/isbn/{isbn_list[0]}-L.jpg"
#                     else:
#                         # Imagen de repuesto si falla todo lo anterior
#                         portada = "https://via.placeholder.com/300x450?text=Sin+Portada"

#                 libros_encontrados.append({
#                     'titulo': doc.get('title', 'Sin título'),
#                     'autores': ", ".join(doc.get('author_name', ['Desconocido'])),
#                     'descripcion': f"Año de publicación: {doc.get('first_publish_year', 'Desconocido')}",
#                     'portada': portada,
#                 })
#             return libros_encontrados
#     except Exception as e:
#         print(f"Error en OpenLibrary: {e}")
#     return []


# ==========================
# Tengo dos llamadas a apis distintas pq a veces google me bloquea y tiro de openlibrary pero va demasiado lento asi que la dejo comentada para la entrega
# de comentar una y dejar otra. La de open library considero que es mas buena pero va mas lenta, lo dejo a gusto personal.
# ==========================
def buscar_libros_api(query):
    # Codificamos la query para evitar errores con tildes o espacios
    query_encoded = urllib.parse.quote(query)
    url = f"https://www.googleapis.com/books/v1/volumes?q={query_encoded}&maxResults=12"
    
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            datos = response.json()
            libros_encontrados = []
            
            for item in datos.get('items', []):
                info = item.get('volumeInfo', {})
                
                # Sincronización exacta con el HTML
                libro = {
                    'titulo': info.get('title', 'Sin título'),
                    'autores': ", ".join(info.get('authors', ['Desconocido'])),
                    'descripcion': info.get('description', 'Sin descripción'),
                    # Validamos que exista la imagen, si no, ponemos una de reemplazo
                    'portada': info.get('imageLinks', {}).get('thumbnail') if info.get('imageLinks') else 'https://via.placeholder.com/150x200?text=Sin+Portada',
                    'editorial': info.get('publisher', 'Desconocida'),
                }
                libros_encontrados.append(libro)
            return libros_encontrados
    except Exception as e:
        print(f"Error en la API: {e}")
    
    return []

def actualizar_estado_libro(request, libro_id):
    if request.method == 'POST':
        nuevo_estado = request.POST.get('nuevo_estado')
        libro = Book.objects.get(id=libro_id)
        libro.status = nuevo_estado
        libro.save()
        messages.success(request, f"Estado de '{libro.title}' actualizado.")
    return redirect('gestionar_favoritos')

def buscador(request):
    query = request.GET.get('q', '')
    page = int(request.GET.get('page', 1)) # Pillamos la página actual (por defecto 1)
    
    resultados = []
    if query:
        resultados = buscar_libros_api(query, page)
    
    # Añadimos 'next_page' y 'prev_page' al contexto
    return render(request, 'buscador.html', {
        'resultados': resultados, 
        'query': query,
        'current_page': page,
        'next_page': page + 1,
        'prev_page': page - 1 if page > 1 else None
    })

def gestionar_favoritos(request):
    if request.method == 'POST':
        accion = request.POST.get('action')
        titulo = request.POST.get('titulo')
        autor = request.POST.get('autor')

        # Obtenemos la lista de favoritos (o la creamos si no existe)
        lista_favs, _ = List.objects.get_or_create(
            user=request.user, 
            tipo='FAVORITES',
            defaults={'name': 'Mis Favoritos', 'description': 'Libros que me encantan'}
        )

        if accion == 'action_add':
            autor_obj, _ = Autor.objects.get_or_create(name=autor)
            genero_defecto, _ = Genre.objects.get_or_create(name="Ficción")

            libro_obj, _ = Book.objects.get_or_create(
                title=titulo,
                author=autor_obj,
                defaults={'genre': genero_defecto, 'number_pages': 0}
            )

            lista_favs.books.add(libro_obj)
            messages.success(request, "Libro añadido a favoritos!")
            
            # Redirección inteligente al referer
            return redirect(request.META.get('HTTP_REFERER', 'buscador'))

        if accion == 'action_delete':
            libro_borrar = Book.objects.filter(title=titulo).first()
            if libro_borrar:
                lista_favs.books.remove(libro_borrar)
                messages.warning(request, "Libro eliminado de tus favoritos.")
            
            return redirect('gestionar_favoritos')

    # Lógica para mostrar la lista (GET)
    if request.method == 'GET':
        lista_obj = List.objects.filter(user=request.user, tipo='FAVORITES').first()
        libros_guardados = lista_obj.books.all() if lista_obj else []
        return render(request, 'lista_favoritos.html', {'libros': libros_guardados})

    return redirect('buscador')