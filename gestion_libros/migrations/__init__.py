

from gestion_libros import models
from django.db import migrations, models as django_models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name ='Book',
            fields=[
                ('id', django_models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', django_models.CharField(max_length=200)),
                ('author', django_models.CharField(max_length=100)),
                ('published_date', django_models.DateField()),
                ('number_pages', django_models.IntegerField()),
                ('genre', django_models.CharField(max_length=50)),
            ],
        )
    ]