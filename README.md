# BookBox - Sistema de Gestión de Biblioteca Personal

##  Descripción
BookBox es una plataforma web desarrollada con **Django 5.2.11** diseñada para que los amantes de la lectura puedan organizar su biblioteca digital. El sistema permite realizar búsquedas en tiempo real conectándose a la API de **Google Books** o **OpenLibrary**, gestionar una base de datos local de autores y libros, y realizar un seguimiento del estado de lectura de cada ejemplar.

---

#  Tecnologías Utilizadas

- **Python 3**
- **Django 5.2**
- **Bootstrap 5**
- **Docker**
- **PostgreSQL / SQLite**
- **Google Books API**
- **HTML5 + CSS3**
- **JavaScript**

---

#  Instrucciones de Ejecución (Docker) MUY IMPORTANTE!!!!

Este proyecto está completamente dockerizado para garantizar su funcionamiento en cualquier entorno.

Se encarece utilizar docker-compose up --build para ejecutar el sistema

Para Gertru:
El acceso a django administration es en http://127.0.0.1:8000/admin
Para poder entra en la página hay que acceder con usuario y contraseña que se crea en Users (dentro de /admin)
Si alguien se baja el repo de nuevo entiendo que tiene que ir primero a admin y crearse un usuario 
(y para entrar en admin hacer un python manage.py createsuperuser)

# Comandos docker

Construir y levantar contenedores: docker-compose up --build

Aplicar migraciones de base de datos: docker-compose exec web python manage-py migrate

Crear superusuario: docker-compose exec web python manage.py createsuperuser

# Reglas de negocio implementadas (hay unas cuantas aquí están algunas)

1. Validación de Unicidad por Usuario
Un usuario no puede añadir el mismo libro dos veces a su lista de favoritos.
Implementación: Antes de guardar, el sistema realiza una consulta filtrando por User, Título y Autor.
Objetivo: Evitar redundancia de datos y asegurar una interfaz limpia sin registros duplicados para el mismo perfil.

2. Normalización de Registros Globales
Reutilización de objetos Book existentes para diferentes usuarios.
Implementación: Uso del método get_or_create() en el backend. 
Si el libro ya fue buscado por otro usuario anteriormente, se vincula el registro existente en lugar de crear uno nuevo.
Objetivo: Optimizar el almacenamiento en la base de datos y mantener la integridad referencial.

3. Restricción de Estados de Lectura
Integridad del flujo de lectura.
Implementación: Validación mediante Choices en el modelo y comprobación en la vista POST.
Objetivo: Impedir que se inyecten estados inválidos (vía manipulación de HTML o herramientas externas), 
forzando que el libro solo pueda estar en uno de los tres estados permitidos: Pendiente, Leyendo o Leído.

4. Control de Acceso y Propiedad (Seguridad de Datos)
Un usuario solo puede gestionar y ver libros que él mismo ha añadido.
mplementación: Uso de request.user en los filtros de las consultas (QuerySets) en el backend.
Objetivo: Garantizar la privacidad de la intranet y evitar que mediante la modificación de IDs en la URL un usuario pueda borrar o editar libros de otro.

5. Sincronización Automática con API Externa
Enriquecimiento de datos locales mediante fuentes externas.
Implementación: Al buscar un libro, el sistema no solo guarda el título, sino que recupera y formatea la mejor calidad de portada disponible (cover_id o ISBN) y los autores desde OpenLibrary.
Objetivo: Asegurar que la base de datos local mantenga una calidad de información uniforme sin que el usuario tenga que rellenar los campos a mano.

6. Gestión de Referencias de Autor
Evitar la duplicidad de entidades de autor.
Implementación: Uso de Autor.objects.get_or_create(name=autor).
Objetivo: Si dos libros diferentes del mismo autor se añaden a la base de datos, ambos deben apuntar al mismo objeto Autor. Esto permite que en el futuro puedas listar "Todos los libros de este autor" de forma coherente.