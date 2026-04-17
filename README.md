# Problema 2 - Closure LR(0)

El programa implementa la función closure para items LR(0).
Empieza con un conjunto inicial de producciones marcadas y va agregando nuevas producciones cuando encuentra un no-terminal después del punto.
Este proceso se repite por rondas hasta que ya no se agregan más elementos, obteniendo así el conjunto completo de la cerradura.

---

## Cómo ejecutar

```bash
python problema2.py
```

Al correr el programa aparecen dos modos:

1. Ingresar gramática manualmente
2. Probar ejemplos predefinidos

---

## Cómo ingresar una gramática a mano

Selecciona la opción 1 y escribe las producciones línea por línea.

Ejemplo:

```
Sp -> S
S -> L
L -> L , E | E
E -> id | ( L )
FIN
```

Reglas importantes:

* Separar todos los símbolos con espacios
* Usar `->` para definir producciones
* Usar `|` para alternativas
* Escribir `FIN` para terminar

Luego el programa pedirá el item inicial:

* Cabeza: Sp
* Cuerpo: S
* Posición del punto: 0

---

## Ejemplo de salida

Entrada:

Sp -> . S

Salida:

Ronda 1:
S -> . L
Ronda 2:
L -> . L , E
L -> . E
Ronda 3:
E -> . id
E -> . ( L )

Final:
...
