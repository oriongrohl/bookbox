from django.contrib import admin
from gestion_libros.models import Book, Editorial, Genre, List, Autor

# Register your models here.

admin.site.register(Book)
admin.site.register(List)   
admin.site.register(Autor)
admin.site.register(Editorial)
admin.site.register(Genre)