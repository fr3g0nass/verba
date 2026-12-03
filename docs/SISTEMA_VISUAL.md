# Sistema visual de Verba

Especificación del sistema editorial con el que Verba compone las entregas.
Implementación: `src/verba/templates/editorial/` (plantilla y CSS) y
`src/verba/preview.py` (decisiones que dependen del contenido). Decisión de
diseño: [0008](decisiones/0008-sistema-editorial.md).

## Idea

**Un dossier técnico compuesto como un libro.** La lectura sigue la tradición
del libro (serif, columna de longitud cómoda, notas y pies precisos) y la
estructura sigue las convenciones de los informes de ingeniería (cajetín,
apartados referenciados, registro de evidencias, marcador por ejercicio). El
documento lo lee un profesor que corrige: todo lo que no le ayuda a localizar,
comparar o comprobar, sobra.

Rasgos que lo hacen reconocible incluso sin imágenes ni color:

1. **La zona colgante.** Una banda de 32 mm a la izquierda de la columna donde
   viven los números, las etiquetas y las letras de los apartados. Todo lo que
   es estructura cuelga; todo lo que es contenido está en la columna.
2. **Las letras alineadas.** La «a)» del enunciado y la «a» de la respuesta
   ocupan la misma posición horizontal: se comparan de un vistazo.
3. **El marcador lateral.** Cada ejercicio tiene una posición fija en el borde
   derecho de sus páginas; la portada sirve de clave de ese índice lateral.
4. **El cajetín.** Los datos de la entrega en una tabla de plano, no en una
   lista decorativa.
5. **La voz IBM Plex.** Serif para leer, Sans para estructurar, Condensed para
   titular, Mono para el código: una sola superfamilia con cuatro registros.

## Tipografía

IBM Plex (OFL 1.1), incluida en `templates/fonts/` como TrueType estática para
que el PDF no dependa de la red ni contenga glifos Type3.

| Uso | Familia y peso | Cuerpo / interlínea |
|---|---|---|
| Título de portada | Plex Sans Condensed SemiBold | 36 / 36,7 pt |
| Título de ejercicio | Plex Sans Condensed SemiBold | 20 / 22 pt |
| Número de ejercicio (zona colgante) | Plex Sans Condensed SemiBold, índigo | 30 pt |
| Títulos de índice y anexo | Plex Sans Condensed SemiBold | 22 pt |
| Texto de la respuesta | Plex Serif Regular | 9,6 / 14,4 pt |
| Enunciado del profesor | Plex Sans Regular, grafito | 8,8 / 13,2 pt |
| Subapartados de la respuesta | Plex Sans SemiBold | 10 pt |
| Etiquetas colgantes, pies, cabeceras | Plex Sans Regular/Medium | 7,4–8 pt |
| Tablas | Plex Sans, cifras tabulares | 8,3 / 11,6 pt |
| Código | Plex Mono Regular (500 para nombres) | 7,8 / 12,2 pt |

Reglas:

- Solo se usan pesos incluidos: Serif 400/400 cursiva/600, Sans 400/400
  cursiva/500/600, Condensed 600, Mono 400/500. Una negrita o cursiva que no
  existe se sintetiza y acaba como Type3 en el PDF (prohibido; `tools/proof.py`
  lo detecta).
- Sin mayúsculas sostenidas para etiquetas. Composición en bandera (sin
  justificar), con partición de palabras en la columna de lectura y sin ella en
  títulos y enunciados.
- Cifras de alineación en todo el documento; tabulares en tablas, folios e índice.

## Color

| Token | Valor | Uso |
|---|---|---|
| `ink` | `#1b1d21` | Texto, filetes estructurales |
| `graphite` | `#4d525a` | Enunciados, texto secundario |
| `pencil` | `#868b93` | Etiquetas, cabeceras, metadatos |
| `hair` | `#d3d6db` | Filetes finos, borde de capturas |
| `tint` | `#f4f5f6` | Fondo del código |
| `indigo` | `#2e3aa8` | **Único acento**: números de ejercicio, letras de apartado de la respuesta, etiquetas de figura/tabla/listado, marcador lateral |
| `review` | `#b3261e` | Solo en modo revisión: lo que falta o es parcial |

El índigo marca identidad y navegación, nunca énfasis de texto. Media
orientativa: menos de 8 apariciones por página. El documento debe funcionar
impreso en blanco y negro.

## Retícula y página

A4, márgenes de 24 mm arriba, 22 mm abajo, 20 mm a la izquierda y 30 mm a la
derecha (el margen derecho aloja el marcador lateral).

```
 20 mm |<- zona colgante 32 ->|6|<---------- columna 122 ---------->| 30 mm
       | números, etiquetas,  | | texto, enunciado, tablas, código  | marcador
       | letras de apartado   | |                                   |
       |<----------------- ancho completo 160 ----------------------->|
```

- Columna de lectura: 122 mm (unos 70 caracteres en Plex Serif 9,6 pt).
- Ancho completo (zona + columna): solo para capturas anchas, tablas de más de
  cuatro columnas y la cabecera de la portada.
- Cada sección (portada, índice, cada ejercicio, anexo) empieza en página nueva.

## Componentes

**Portada.** Arriba a la izquierda, centro, asignatura y curso. Arriba a la
derecha, la clave del marcador lateral: cada ejercicio con su título y sus
puntos, en la misma altura que tendrá su marcador en el resto del documento.
Abajo, el título (Condensed 36 pt) y el cajetín: alumno/a, grupo, profesor/a,
fecha y los datos del modelo (ejercicios con respuesta, puntos, páginas). Solo
aparecen los campos que existen; no hay números gigantes ni imágenes de relleno.

**Índice.** Número de ejercicio colgante en índigo, título en serif, guía de
puntos y página real; debajo, en sans pequeña, los hechos del ejercicio
(puntos, apartados, figuras, tablas, listados). Después, la lista de figuras,
tablas y listados con su etiqueta colgante y su página. Las páginas salen de
una primera impresión (los enlaces internos del PDF dan la página de cada
destino) y se imprimen en la segunda.

**Apertura de ejercicio.** Número colgante, título y una línea de hechos. A la
derecha de la página, el marcador lateral del ejercicio.

**Enunciado.** Etiqueta colgante «Enunciado» con la página del PDF del profesor.
Texto en sans grafito; los apartados conservan su marca original («a)», «7.»)
colgada a la derecha de la zona colgante.

**Respuesta.** Etiqueta colgante «Respuesta». Texto en serif. Los títulos «a) …»
que escribe el alumno cuelgan su letra en índigo, en la misma posición que la
del enunciado. Los archivos cuyo nombre declara un apartado
(`exercici-1b-compartir.png`) se colocan detrás de la sección de ese apartado;
sin esa declaración, nada se mueve.

**Capturas.** Tres tratamientos según la proporción real de la imagen
(80 % de su tamaño a 96 ppp, para que el texto de la interfaz no compita con el
del documento; nunca se amplían):

| Tratamiento | Cuándo | Ancho | Pie |
|---|---|---|---|
| Completa | proporción ≥ 1,3 y ≥ 1000 px | hasta 160 mm | debajo, número colgante |
| Columna | el resto | hasta 122 mm | al lado, en la zona colgante, alineado abajo |
| Pequeña | diálogos, móviles (proporción < 1,05) o < 420 px | hasta 80 mm | al lado |

Altura máxima 170 mm. Borde de 0,4 pt. El pie es «Figura N» y, solo si existe en
el modelo, el texto del alumno. No se inventan pies.

**Tablas.** Numeradas («Tabla N», colgante). Filete de 0,8 pt arriba y abajo,
0,5 pt bajo la cabecera, 0,3 pt entre filas; sin líneas verticales ni fondos.
Cifras alineadas a la derecha. La cabecera se repite al partirse; las filas no
se parten.

**Código.** Listados numerados («Listado N» colgante), nombre del archivo en mono
y lenguaje a la derecha. Fondo `tint` solo en la columna; los números de línea
cuelgan en el margen interior; las líneas largas continúan con sangría de cuatro
caracteres. Resaltado sobrio: azul índigo para palabras clave, verde para
cadenas, gris para comentarios, sin negritas ni cursivas sintéticas.

**Listas y párrafos.** Listas de hasta cuatro elementos no se parten; la frase
que introduce una lista, tabla o listado no se separa de ella. Viudas y huérfanas: 3.

**Cabeceras y pies** (cajas de margen CSS): arriba, título de la actividad a la
izquierda y sección actual a la derecha («2 Crear usuaris…», «Índice»,
«Anexo…»); abajo, nombre del alumno a la izquierda y «página / total» a la
derecha. La portada no lleva ninguno.

**Anexo «Archivos de la entrega».** Tabla con cada archivo, ejercicio, tipo y
estado («incluido» / «no incluido»). Configurable con `annex_files`.

**Ejercicios incompletos.** Siempre aparecen con su apertura y su enunciado. Sin
archivos: nota neutra en cursiva («No se ha encontrado ninguna respuesta…»).

## Modo revisión y versión final

- **Final:** exactamente lo descrito arriba.
- **Revisión:** añade bajo la apertura el estado del ejercicio (en gris si está
  completo, en rojo si es parcial o falta), las incidencias y los archivos
  usados; bajo cada figura, el archivo de origen; en el anexo, el motivo de cada
  archivo no incluido y los avisos del motor. En pantalla, una barra superior
  con el recuento. Nada de esto llega a la versión final.

## Lo que este sistema evita a propósito

Números gigantes decorativos, etiquetas en mayúsculas espaciadas, tarjetas y
cajas redondeadas, sombras, degradados, paletas llamativas, composiciones
centradas y simétricas, separadores sin función, fuentes de moda y cualquier
aspecto de aplicación web impresa.

## Verificación

`python tools/proof.py <carpeta>` imprime el documento con Edge/Chrome (dos
pasadas para el índice), lo convierte en imágenes página a página y falla si
encuentra una fuente que no sea Plex o una fuente Type3. Las páginas se revisan
una a una: jerarquía, saltos, huérfanas, capturas, código, tablas, cabeceras,
pies y caracteres especiales.
