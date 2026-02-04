

from django import forms
from gestion_libros.models import Book, List


class ListForm(forms.ModelForm):
    class Meta:
        model = List
        fields = ['name', 'user', 'tipo', 'description', 'books']