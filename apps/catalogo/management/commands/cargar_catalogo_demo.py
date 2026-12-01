from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalogo.models import Autor, Categoria, Ejemplar, Material

# (título, autores, ISBN o None, editorial, año, categoría, materia, copias, ubicación)
LIBROS = [
    ("Clean Code", ["Robert C. Martin"], "9780132350884", "Prentice Hall", 2008,
     "Programación", "Ingeniería de software", 3, "Estantería A-1"),
    ("Design Patterns", ["Erich Gamma", "Richard Helm", "Ralph Johnson", "John Vlissides"], "9780201633610",
     "Addison-Wesley", 1994, "Programación", "Arquitectura de software", 2, "Estantería A-1"),
    ("Introduction to Algorithms", ["Thomas H. Cormen", "Charles E. Leiserson", "Ronald L. Rivest", "Clifford Stein"],
     "9780262033848", "MIT Press", 2009, "Programación", "Algoritmos", 2, "Estantería A-2"),
    ("Computer Networking: A Top-Down Approach", ["James F. Kurose", "Keith W. Ross"], "9780133594140",
     "Pearson", 2016, "Redes", "Redes de computadores", 3, "Estantería B-1"),
    ("Operating System Concepts", ["Abraham Silberschatz", "Peter B. Galvin", "Greg Gagne"], None,
     "Wiley", 2018, "Sistemas operativos", "Sistemas operativos", 2, "Estantería B-2"),
    ("Database System Concepts", ["Abraham Silberschatz", "Henry F. Korth", "S. Sudarshan"], None,
     "McGraw-Hill", 2019, "Bases de datos", "Bases de datos", 2, "Estantería C-1"),
    ("Cien años de soledad", ["Gabriel García Márquez"], None,
     "Sudamericana", 1967, "Literatura", "Novela", 2, "Estantería D-1"),
    ("Don Quijote de la Mancha", ["Miguel de Cervantes"], None,
     "Real Academia Española", 2004, "Literatura", "Novela clásica", 1, "Estantería D-1"),
    ("The Web Application Hacker's Handbook", ["Dafydd Stuttard", "Marcus Pinto"], None,
     "Wiley", 2011, "Ciberseguridad", "Seguridad web", 2, "Estantería E-1"),
    ("Python Crash Course", ["Eric Matthes"], None,
     "No Starch Press", 2019, "Programación", "Python", 3, "Estantería A-3"),
]


class Command(BaseCommand):
    help = "Carga materiales y ejemplares de prueba. Se puede ejecutar varias veces sin duplicar datos."

    @transaction.atomic
    def handle(self, *args, **options):
        numero = 0
        materiales_nuevos = 0
        ejemplares_nuevos = 0
        for titulo, autores, isbn, editorial, anio, categoria, materia, copias, ubicacion in LIBROS:
            cat, _ = Categoria.objects.get_or_create(nombre=categoria)
            material, creado = Material.objects.get_or_create(
                titulo=titulo,
                defaults={"isbn": isbn, "editorial": editorial, "anio_publicacion": anio,
                          "categoria": cat, "materia": materia},
            )
            materiales_nuevos += creado
            for nombre in autores:
                autor, _ = Autor.objects.get_or_create(nombre=nombre)
                material.autores.add(autor)
            for _copia in range(copias):
                numero += 1  # la numeración es fija, por eso el comando no duplica al repetirse
                _, nuevo = Ejemplar.objects.get_or_create(
                    identificador=f"LIB-{numero:04d}",
                    defaults={"codigo_barras": f"BC-{numero:07d}", "material": material,
                              "ubicacion": ubicacion},
                )
                ejemplares_nuevos += nuevo
        self.stdout.write(self.style.SUCCESS(
            f"Listo: {materiales_nuevos} materiales y {ejemplares_nuevos} ejemplares nuevos."))
