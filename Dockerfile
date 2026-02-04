# 1. Usamos una imagen oficial de Python
FROM python:3.11-slim

# 2. Evita que Python genere archivos .pyc y que el buffer se pierda
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# 3. Directorio de trabajo dentro del contenedor
WORKDIR /app

# 4. Instalamos las dependencias del sistema necesarias
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc-dev \
    && rm -rf /var/lib/apt/lists/*

# 5. Instalamos las librerías de Python
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copiamos el resto del código del proyecto
COPY . /app/

# 7. Comando para arrancar la app
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]