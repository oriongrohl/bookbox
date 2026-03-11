from django.db import models
from django.forms import ValidationError
from django.contrib.auth.models import User

# Create your models here.

# author model
class Autor(models.Model):
    name = models.CharField(max_length=100)
    biography = models.TextField()
    
    def __str__(self):
        return self.name

class Editorial(models.Model):
    name = models.CharField(max_length=100)
    country = models.CharField(max_length=50)
    
    def __str__(self):
        return self.name

class Genre(models.Model):
    name = models.CharField(max_length=50)
    
    def __str__(self):
        return self.name

# book model
class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.ForeignKey(Autor, on_delete=models.CASCADE)
    year_published = models.IntegerField(null=True, blank=True) # para simplificar vamos a usar un entero en lugar de una fecha completa pq hay libros antiguos que no tienen fecha exacta de publicacion
    number_pages = models.IntegerField()
    genre = models.ForeignKey(Genre, on_delete=models.CASCADE)
    editorial = models.ForeignKey(Editorial, on_delete=models.CASCADE, null=True, blank=True) # null y blank provisional para evitar problemas con los libros de prueba, pero en un proyecto real esto no deberia ser null ni blank
    number_edition = models.IntegerField(null=True, blank=True)

    STATUS_CHOICES = [
        ('PENDIENTE', '📖 Pendiente'),
        ('LEYENDO', '👓 Leyendo'),
        ('LEIDO', '✅ Leído'),
    ]
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='PENDIENTE'
    )

    # REGLA DE NEGOCIO 1: Un libro no puede tener menos de 10 páginas
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.number_pages < 10:
            raise ValidationError('A book must have at least 10 pages!')

    def __str__(self):
        return self.title
    

# list model
class List(models.Model):

    # REGLA DE NEGOCIO 2: definimos los tipos de lista para evitar codigo duplicado - arquitectura limpia
    TIPO_LISTA = [
        ('FAVORITES', 'Favorites'),
        ('TO_READ', 'To Read'),
        ('READ', 'Read'),
        ('CUSTOM', 'Custom'),
    ]
    name = models.CharField(max_length=100, null=True, blank=True) # null y blank provisional para evitar problemas con las listas de prueba, pero en un proyecto real esto no deberia ser null ni blank
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    tipo = models.CharField(max_length=10, choices=TIPO_LISTA, default='FAVORITES')
    description = models.TextField()
    books = models.ManyToManyField(Book, related_name='lists')

    def get_tipo_display(self):
        return dict(self.TIPO_LISTA).get(self.tipo, 'Unknown')

    def clean(self): # REGLA DE NEGOCIO 3: Las listas favorites to read y read no pueden repetirse
        existe = List.objects.filter(user=self.user, tipo=self.tipo).exclude(pk=self.pk).exists()
        if existe and self.tipo in ['FAVORITES', 'TO_READ', 'READ']:
            raise ValidationError(f"Ya tienes una lista de tipo '{self.get_tipo_display()}'. No puedes duplicarla.")

    def __str__(self):
        return self.name
    
