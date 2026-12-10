# Descarga de canciones (songs download)

Descarga canciones y listas de reproducción completas de YouTube como archivos MP3, desde una ventana pequeña.

**[Read in English](README.md)**

Lo que hace por ti:

- Guarda cada canción como un MP3 llamado **"Artista - Canción"**, con el artista, el título y una portada cuadrada guardados dentro, para que los teléfonos y los reproductores de música las muestren bien.
- Descarga **listas de reproducción completas**, cada una en su propia carpeta, conservando el orden de la lista.
- ¿No tienes el enlace? Escribe **`? Artista - Canción`** y encuentra la canción en YouTube.
- **Recorta el silencio** al inicio y al final de cada canción.
- Deja todas las canciones con un **volumen parecido**, sin perder calidad.
- Agrega la **letra** de cada canción (cuando se encuentra).
- **Revisa tu biblioteca**: qué falta y qué canciones tienes dos veces.
- Funciona en **español e inglés**.

Funciona en Windows 10 y 11. Necesita **conexión a internet** para descargar canciones y letras; recortar el silencio, igualar el volumen y revisar tu biblioteca funcionan sin ella.

> **Úsala con responsabilidad.** Descarga solo lo que tienes derecho a conservar, como tus propios videos o música con licencia libre. Los términos de YouTube solo permiten descargar con las funciones del propio YouTube; cómo usas este programa es tu responsabilidad. Ver [Acerca de](#16-acerca-de).

## Contenido

1. [Instalación (una sola vez)](#1-instalación-una-sola-vez)
2. [Inicio rápido](#2-inicio-rápido)
3. [Cómo usar la app](#3-cómo-usar-la-app)
4. [Opciones](#4-opciones)
5. [Listas de reproducción](#5-listas-de-reproducción)
6. [Buscar por nombre](#6-buscar-por-nombre)
7. [Cómo se nombran las canciones](#7-cómo-se-nombran-las-canciones)
8. [Recortar el silencio](#8-recortar-el-silencio)
9. [Igualar el volumen](#9-igualar-el-volumen)
10. [Letras](#10-letras)
11. [Revisar la biblioteca](#11-revisar-la-biblioteca)
12. [Corregir un nombre equivocado](#12-corregir-un-nombre-equivocado)
13. [Cuando algo sale mal](#13-cuando-algo-sale-mal)
14. [Para usuarios avanzados: la línea de comandos](#14-para-usuarios-avanzados-la-línea-de-comandos)
15. [Qué hay en la carpeta](#15-qué-hay-en-la-carpeta)
16. [Acerca de](#16-acerca-de)

---

## 1. Instalación (una sola vez)

Hay dos formas. Las dos son gratis y dan la misma app.

- **El instalador** (lo más fácil): un archivo que incluye todo. Elige este si no estás seguro.
- **El ZIP**: para quien ya usa Python, o quiere ver y cambiar cómo funciona la app.

Las dos necesitan conexión a internet mientras se instalan.

### Opción A: el instalador (recomendado)

1. Ve a la **[página de versiones (Releases)](https://github.com/Burjand/download-songs/releases/latest)** de este proyecto y descarga **`Songs-download-setup-<versión>.exe`**.
2. Ábrelo. Windows puede mostrar **"Windows protegió su PC"**, porque la app es nueva y no está firmada con un certificado de pago. Presiona **Más información** y después **Ejecutar de todas formas**.
3. Sigue los pasos. Uno de ellos pregunta **dónde guardar tus canciones**: de forma predeterminada, una carpeta **Songs download** dentro de tu carpeta Música. Tu `links.txt` también va ahí.
4. Al final descarga yt-dlp y las demás partes que la app necesita desde PyPI, el sitio oficial de paquetes de Python (cerca de un minuto: mantén la conexión a internet). Si falla, la app ofrece descargarlas la primera vez que se abre.
5. Listo: abre **Songs download** desde el menú Inicio.

Se instala solo para tu usuario de Windows y no necesita permisos de administrador. Python, ffmpeg y Deno vienen dentro; nada más cambia en tu computadora. Para actualizar, descarga y ejecuta el instalador más nuevo: tus canciones, enlaces y ajustes se quedan. Para desinstalar, usa **Configuración de Windows → Aplicaciones**; tus canciones, `links.txt` y ajustes se conservan.

### Opción B: el ZIP, con tu propio Python

El ZIP contiene **todo lo que la app necesita, excepto Python y sus complementos** (unos cuantos paquetes de Python, que se instalan con un solo comando). Los dos programas de apoyo, **ffmpeg** y **Deno**, ya vienen dentro. Toma unos 5 minutos.

**Antes de empezar: cómo abrir PowerShell.** Algunos pasos te piden escribir un comando en PowerShell, la ventana de comandos de Windows. Presiona la **tecla Windows**, escribe `powershell` y presiona **Enter**. Para ejecutar un comando, escríbelo (o pégalo con clic derecho) y presiona **Enter**.

#### Paso 1: Consigue la app

1. En la **[página de versiones (Releases)](https://github.com/Burjand/download-songs/releases/latest)**, descarga **`Songs-download-<versión>.zip`**.
2. Haz clic derecho en el archivo descargado, elige **Extraer todo…** y pon la carpeta donde quieras (por ejemplo, en tu carpeta Música).

Usa el archivo de la página de versiones, no el botón verde **Code → Download ZIP**: ese da solo el código, sin ffmpeg ni Deno, y puede no estar terminado (ver [Usar el código en su lugar](#usar-el-código-en-su-lugar)).

#### Paso 2: Instala Python

Python es el lenguaje en el que está escrita la app.

1. Abre **Microsoft Store**, busca **Python Install Manager** y presiona **Instalar** (u **Obtener**).
2. Abre PowerShell y escribe:

   ```
   python --version
   ```

   La primera vez puede hacerte algunas preguntas de configuración: acepta las respuestas sugeridas (presiona **Enter** o **Y**). Si todavía no tienes Python, descarga el más reciente por sí solo. Cuando muestre algo como `Python 3.14.0`, Python está listo.

*Otras formas de conseguirlo: el "Python install manager" de python.org/downloads, o este comando en PowerShell: `winget install 9NQ7512CXL7T`*

#### Paso 3: Instala los complementos de Python

**Cierra PowerShell y abre uno nuevo** (para que Windows encuentre el Python que acabas de instalar). Luego ejecuta esta línea:

```
python -m pip install -U "yt-dlp[default]" mutagen numpy sv-ttk
```

Cuando termina, dice `Successfully installed` y una lista de nombres. Qué son, por si te da curiosidad:

- **yt-dlp** descarga de YouTube.
- **mutagen** escribe dentro del MP3 el nombre de la canción, el artista, la letra y la portada.
- **numpy** mide el volumen para encontrar el silencio.
- **sv-ttk** le da a la ventana el aspecto de Windows 11 (opcional: sin él la app se ve más sencilla, pero funciona igual).

#### Paso 4: Abre la app

Haz doble clic en **`songs download.pyw`**. Si Windows pregunta con qué programa abrirlo, elige **Python**.

La app se abre en el idioma de Windows (español o inglés). El botón **English / Español** lo cambia cuando quieras.

Cada vez que se abre, la app revisa que todo esté ahí:

- Si falta un complemento de Python, muestra un mensaje con el comando del Paso 3.
- Si falta ffmpeg o Deno (se borró la carpeta `bin`, o usas el código en lugar del ZIP), aparece en la app una línea roja que empieza con **PROBLEMA**, con el comando que lo instala.

#### Usar el código en su lugar

El código (del botón verde **Code**, o de `git clone`) es la misma app sin la carpeta `bin`. Para usarlo, sigue los Pasos 2 a 4 y además instala ffmpeg y Deno, una línea a la vez:

```
winget install --id Gyan.FFmpeg -e
winget install --id DenoLand.Deno -e
```

Después cierra PowerShell, abre uno nuevo y compruébalos: `ffmpeg -version` y `deno --version` deben mostrar un número de versión (Deno 2.3.0 o más nuevo).

---

## 2. Inicio rápido

1. Abre **`links.txt`** (junto a la app) con el Bloc de notas y pega enlaces de YouTube, **uno por línea**. Pueden ser canciones, listas de reproducción o ambas. ¿No tienes el enlace? Escribe el nombre de la canción después de un signo de interrogación, así: `? Artista - Canción`. Guárdalo.
2. Abre la app y presiona **▶ Hacer todo**.
3. Presiona **Abrir carpeta de música** para ver tus canciones.

Para una sola canción rápida: pega su enlace (o escribe `? Artista - Canción`) en el cuadro de arriba de la app y presiona **Descargar**.

Mantén la computadora conectada a internet mientras descarga. Si no hay conexión, la app lo dice y no empieza (ver [Cuando algo sale mal](#13-cuando-algo-sale-mal)).

---

## 3. Cómo usar la app

**Archivo de enlaces.** La app lee tus enlaces de `links.txt`, junto a la app. **Editar enlaces** lo abre en el Bloc de notas. **Elegir…** te deja usar otro archivo `.txt`; **Predeterminado** vuelve a `links.txt`. La app recuerda tu elección.

**Enlace o búsqueda.** Pega un enlace, o escribe `?` y el nombre de una canción (ver [Buscar por nombre](#6-buscar-por-nombre)), y presiona **Descargar** (o Enter). Haz clic derecho en el cuadro para **Pegar** (y Cortar, Copiar, Seleccionar todo). Si escribes un nombre sin el `?`, la app pregunta si quieres buscarlo.
- Con **"también recortar, igualar volumen y agregar letras"** marcado, la canción recibe el tratamiento completo.
- Sin marcar, solo se descarga.

**Los botones principales:**

- **Descargar lista**: descarga todos los enlaces del archivo de enlaces. Solo las canciones **nuevas**: todo lo ya descargado se omite, así que puedes usarlo tantas veces como quieras.
- **Recortar silencio**: recorta el silencio de todas las canciones que aún no se han recortado.
- **Igualar volumen**: deja todas las canciones con un volumen parecido (ver [Igualar el volumen](#9-igualar-el-volumen)).
- **Agregar letras**: agrega la letra a todas las canciones que aún no la tienen.
- **▶ Hacer todo**: los cuatro anteriores, uno tras otro.

**Otros botones:**

- **↻ Reintentar enlaces fallidos**: vuelve a descargar solo los enlaces que fallaron la última vez (el botón muestra cuántos). Está en gris cuando nada falló.
- **Revisar biblioteca…**: un informe de lo que falta y de las canciones que tienes dos veces (ver [Revisar la biblioteca](#11-revisar-la-biblioteca)).
- **Abrir carpeta de música**: abre la carpeta con tus canciones.
- **⚙ Opciones**: ver [Opciones](#4-opciones).
- **English / Español**: cambia el idioma de toda la app. El botón muestra el idioma **al que** vas a cambiar.
- **?**: ayuda breve, la versión y un botón que abre este manual. La versión instalada también muestra dónde están tus archivos; la versión ZIP muestra los comandos de instalación, con un botón que copia el comando del Paso 3.

**Mientras la app trabaja:**

- **Total** muestra la tarea completa (por ejemplo, "enlace 2 de 5 · canción 7 de 31"). **Archivo** muestra la canción actual.
- Los demás botones esperan a que termine. **Cancelar**, **?**, **Abrir carpeta de música** y el botón de idioma siguen funcionando.
- **Cancelar** siempre se detiene en un **punto seguro**, así que ninguna canción queda dañada. Presiona el mismo botón más tarde y continúa donde se quedó.
- Si cierras la ventana, la app pregunta si quieres cancelar y luego se cierra sola en el punto seguro.
- Mientras tanto puedes usar otras ventanas. Cuando una tarea que tardó más de 30 segundos termina mientras estás en otra ventana, el **botón de la app en la barra de tareas parpadea** y Windows reproduce su sonido.

**Al terminar,** la línea de abajo dice:

- **¡Completado!** Todo salió bien.
- **Completado: 2 enlaces fallaron, 3 sin letra, 1 advertencia (ver registro).** Lee las líneas naranjas y rojas del registro.
- **Cancelado. Vuelve a ejecutarlo para continuar donde se quedó.** Presionaste Cancelar.

**El registro** (el interruptor "Mostrar registro") muestra lo que la app está haciendo, paso a paso: canciones guardadas (verde), advertencias (naranja) y errores (rojo). Las líneas grises vienen del propio programa de descarga y siempre están en inglés. Haz clic derecho en él para **copiar** líneas, por ejemplo un mensaje de error para pedir ayuda. Una copia de cada registro se guarda 7 días en `machinery\data\logs\`.

**La ventana** se abre donde la dejaste la última vez, con el mismo tamaño (o maximizada, si lo estaba). Si ese lugar ya no está en la pantalla, por ejemplo después de desconectar un segundo monitor, se abre en el lugar normal.

**"yt-dlp tiene 45 días de antigüedad".** yt-dlp, el programa de descarga que usa la app, necesita actualizarse cada pocas semanas porque YouTube cambia todo el tiempo. Cuando tiene más de 40 días, una línea naranja arriba lo avisa. Presiona **Actualizar ahora**, espera a que el registro diga que terminó y después cierra y vuelve a abrir la app.

---

## 4. Opciones

Presiona **⚙ Opciones**:

- **Carpeta de música**: el nombre de la carpeta de tus canciones (está junto a la app). Si lo cambias, las canciones ya descargadas se quedan en la carpeta anterior; muévelas tú.
- **Nombres de archivo**: "Artista - Canción" (el predeterminado) o solo "Canción".
- **Pausa entre descargas**: una espera corta y al azar entre canciones (de 3 a 8 segundos de forma predeterminada), para que YouTube no te bloquee. Súbela si muchas descargas empiezan a fallar.
- **Agregar los enlaces pegados al archivo de enlaces**: también guarda en `links.txt` cada enlace que pegues. En una búsqueda, guarda el enlace que encontró.
- **Portadas cuadradas**: conserva el cuadrado central de la imagen de cada canción (activado de forma predeterminada). Desactívalo para conservar la imagen ancha completa del video.
- **Silencio por debajo de**: qué tan bajo debe ser un sonido para contar como silencio. El predeterminado, -50, es muy bajo. Usa -60 para conservar entradas y finales muy suaves. Usa -40 para quitar también el siseo o ruido de los extremos.
- **Silencio a conservar**: cuánto silencio dejar antes y después de la música (0.1 y 0.5 segundos de forma predeterminada), para no cortar nunca la primera nota ni el final que se desvanece.
- **Igualar el volumen en "Hacer todo" y en los enlaces pegados**: activado de forma predeterminada. El botón **Igualar volumen** funciona de todos modos.
- **Volumen objetivo**: qué tan fuerte deben sonar las canciones, en LUFS. El predeterminado, -14, es más o menos el que usan YouTube y Spotify. Un número más bajo (como -18) deja todas las canciones más suaves, pero permite que más canciones bajas lo alcancen sin distorsionarse.
- **Reemplazar las letras que ya existen**: buscar la letra otra vez incluso para las canciones que ya la tienen.
- **Actualizar yt-dlp**: instala la versión más nueva del programa de descarga (el resultado sale en el registro). Después cierra y vuelve a abrir la app.
- **Restaurar valores predeterminados**: deja todas las opciones como estaban al principio.

---

## 5. Listas de reproducción

**Se guarda como una sola canción** (en `music\`):

- un video normal: `youtube.com/watch?v=...`
- una canción que abriste **dentro** de una lista o un Mix: `youtube.com/watch?v=...&list=...` (solo se descarga esa canción)
- `youtu.be/...`, `youtube.com/shorts/...`, canciones de YouTube Music

**Se guarda como lista** (todas las canciones, en `music\<nombre de la lista>\`):

- la página de una lista: `youtube.com/playlist?list=...`
- listas y álbumes de YouTube Music
- un canal entero: `youtube.com/@Canal/videos` (cuidado, pueden ser muchísimas)

Para obtener el enlace de una lista, abre la lista en sí (no una de sus canciones) o usa su botón **Compartir**. El registro muestra "(canción)" o "(LISTA)" junto a cada enlace.

Es bueno saber:

- Cada carpeta de lista está completa, aunque hayas descargado algunas de sus canciones por separado (esas canciones quedan dos veces, una en cada lugar). [Revisar la biblioteca](#11-revisar-la-biblioteca) encuentra esas copias y puede quitar las de la carpeta principal.
- Si dejas el enlace de una lista en `links.txt`, su carpeta se mantiene al día: las canciones que se agreguen a la lista en YouTube se descargan la próxima vez.

**Conservar el orden de la lista.** Los reproductores muestran las canciones de una carpeta por nombre, así que el orden que la lista tiene en YouTube se pierde. Por eso cada carpeta de lista también recibe un pequeño archivo de lista, **`<nombre de la lista>.m3u8`**, con sus canciones en el orden de YouTube. Se actualiza cada vez que descargas esa lista. Para usarlo en tu teléfono:

1. Copia la carpeta de la lista al teléfono como siempre (el archivo `.m3u8` está dentro).
2. En el teléfono, abre un administrador de archivos, busca el archivo `.m3u8` y tócalo (o usa **Abrir con…**) y elige **Musicolet**.
3. Elige la opción de agregarlo a las listas de Musicolet ("Add to Musicolet's playlist") y crea una lista nueva.
4. Revisa que el número de canciones encontradas coincida con la carpeta. Musicolet encuentra cada canción por su nombre de archivo, así que no les cambies el nombre en el teléfono.

Cuando la lista cambie más adelante, borra la lista anterior en Musicolet antes de importar el archivo nuevo; si no, las canciones nuevas se agregan al final. Otros reproductores (Poweramp, VLC…) también pueden abrir archivos `.m3u8`.
- Un video privado o borrado no detiene el resto de la lista. La lista aparece como fallida, y la siguiente vez solo se vuelve a intentar lo que falta.
- Para descargar una lista otra vez desde cero, borra su carpeta en `music\` y su archivo en `machinery\data\playlist_archives\`.
- Si en YouTube le cambian el nombre a una lista, las canciones nuevas van a una carpeta con el nombre nuevo.

---

## 6. Buscar por nombre

Cuando no tienes el enlace, escribe el nombre de la canción en una línea que empiece con **signo de interrogación**, en `links.txt` o en el cuadro de arriba de la app:

```
? Artista - Canción
```

La app busca en YouTube y revisa los primeros resultados. **Prefiere**, en este orden:

1. el audio oficial de la canción en YouTube (del canal "Tema" del artista);
2. los videos cuyo título dice **audio**, **HQ**, **lyrics** o **letra**: normalmente tienen solo la canción, sin escenas ni introducciones de video;
3. otros videos, con los videoclips oficiales al final (suelen tener introducciones o escenas extra).

Las versiones en vivo, covers, karaoke, remixes, "slowed", "8D" y similares se saltan, **a menos que tu búsqueda pida una** (por ejemplo `? Artista - Canción en vivo`). Los videos muy largos y las transmisiones en directo también se saltan.

Después de descargar la canción, la app **cambia la línea** de `links.txt` por el enlace que encontró, y conserva tu búsqueda como nota después de `#`:

```
https://www.youtube.com/watch?v=...  # ? Artista - Canción
```

Así se usa siempre el mismo video, y puedes ver cuál eligió. El registro también muestra el título y el canal del video elegido. **Si eligió el equivocado:** cambia esa línea por el enlace correcto, borra la canción equivocada y vuelve a descargar.

---

## 7. Cómo se nombran las canciones

La app nombra cada canción **"Artista - Canción.mp3"**. Decide el nombre en este orden:

1. **La información musical del propio YouTube.** Es el recuadro "Música" que aparece debajo de muchos videos oficiales, y todos los videos de los canales "Artista - Topic". Es la fuente más confiable.
2. **El título del video**, dividido en " - " (un guion con espacios, para que nombres como "Jay-Z" queden enteros). Primero se quitan las palabras sobre el *video*: (Official Music Video), [HD], (Lyrics), (Video Oficial), (Letra)… Las palabras sobre la *canción* se quedan, como (Remastered 2009), (En Vivo) o "ft. Alguien".
3. **Sin guion en el título:** el título es la canción y el nombre del canal es el artista.

El mismo artista y título se guardan dentro del MP3, que es lo que muestran los teléfonos y los reproductores. La portada es la miniatura del video, recortada a su cuadrado central (la mayoría de las miniaturas musicales son una portada de álbum cuadrada con barras a los lados). La opción **Portadas cuadradas** lo desactiva.

Los caracteres que Windows no permite en los nombres de archivo se cambian por otros parecidos. Por ejemplo, "AC/DC" se vuelve "AC⧸DC" en el nombre del archivo, mientras que el artista guardado dentro del MP3 sigue siendo "AC/DC".

**Si ya hay una canción con el mismo nombre:**

- Si es el **mismo video**, se omite. No se crea un duplicado.
- Si es un **video distinto**, al nuevo se le agrega su código de video: "Canción [código-del-video].mp3". Nada se omite sin avisarte.

**Límites:** los títulos escritos "Canción - Artista" o "Canción | Artista" no se pueden distinguir automáticamente. La línea **"Guardado: ..."** del registro muestra cada nombre; corrige los equivocados como se explica en [Corregir un nombre equivocado](#12-corregir-un-nombre-equivocado).

---

## 8. Recortar el silencio

Para cada canción que aún no se ha recortado, la app:

1. Escucha la canción y encuentra dónde empieza y termina de verdad la música. Todo lo que sea más bajo que la opción **"Silencio por debajo de"** cuenta como silencio.
2. Recorta el silencio de antes y de después, dejando un pequeño margen (la opción **"Silencio a conservar"**).
3. Recorta **sin volver a convertir la canción**, así que no se pierde calidad. El nombre, la portada y la letra se conservan.
4. Marca la canción como recortada, así que la próxima vez se omite al instante. Las canciones casi sin silencio (menos de un cuarto de segundo) se dejan como están, y también se marcan.

Trabaja con varias canciones a la vez (hasta 4, según tu computadora), así que la primera vez con una carpeta grande es mucho más rápida.

Solo quita **silencio**: las introducciones habladas, los aplausos o el final de un videoclip se quedan.

Una advertencia que dice **"sin sonido por encima de ..."** suele significar una descarga dañada. Ver [Cuando algo sale mal](#13-cuando-algo-sale-mal).

---

## 9. Igualar el volumen

Los videos se suben con volúmenes muy distintos. YouTube los iguala solo mientras los ves, así que las canciones descargadas conservan las diferencias, y se notan cuando el reproductor las mezcla. **Igualar volumen** lo arregla. Para cada canción que aún no se ha igualado, la app:

1. Mide qué tan fuerte **suena** la canción para las personas (en LUFS, la unidad que usan YouTube y Spotify) y su pico más alto.
2. La lleva al **Volumen objetivo** de Opciones (-14 LUFS de forma predeterminada), en pasos pequeños de 1.5 dB, que es más o menos la diferencia más pequeña que se alcanza a oír.
3. Nunca sube una canción tanto que se distorsione. Una canción baja solo se sube hasta donde es seguro, y el registro lo dice.
4. Escribe el cambio en el ajuste de volumen del propio MP3, **sin volver a convertir la canción**. Así no pierde calidad, y cualquier reproductor (en cualquier teléfono o computadora) la reproduce con el volumen nuevo.
5. Anota el cambio dentro de la canción, para saltarla la próxima vez.

Trabaja con varias canciones a la vez, como el recorte. Si después cambias el objetivo, presiona **Igualar volumen** otra vez: las canciones se ajustan al nuevo objetivo.

**Se puede deshacer**, exactamente. En PowerShell, en la carpeta de la app:

```
python -m machinery volume --undo
```

---

## 10. Letras

Las letras vienen de **LRCLIB** (lrclib.net), una base de datos de letras gratuita. No necesitas cuenta.

Para cada canción sin letra, la app busca:

1. el mismo artista y título, con la misma duración (2 segundos más o menos);
2. el mismo artista y título, con cualquier duración (los videoclips suelen durar más que la versión del álbum, pero la letra es la misma);
3. una búsqueda, aceptada solo si el artista **y** el título coinciden de verdad.

Cada búsqueda también se intenta con nombres más sencillos. Por ejemplo, "Canción (Rock Cover by Una Banda)" se vuelve "Canción", "Canción ft. Alguien" se vuelve "Canción", y "Artista A, Artista B" se vuelve "Artista A". El registro muestra con qué coincidió cada canción, así que es fácil notar una coincidencia equivocada.

La letra se guarda dentro del MP3 como texto simple, donde la buscan Musicolet, Poweramp, foobar2000, iTunes y la mayoría de los reproductores. Las canciones instrumentales reciben el texto "[Instrumental]" para no buscarlas otra vez. **Para ver las letras en tu teléfono, vuelve a copiar las canciones** y deja que el reproductor las revise.

Las canciones sin letra aparecen en `machinery\data\lyrics_not_found.txt`. Qué puedes hacer:

- **El nombre está mal:** corrígelo (ver [Corregir un nombre equivocado](#12-corregir-un-nombre-equivocado)) y vuelve a presionar **Agregar letras**.
- **Es un cover de un intérprete que LRCLIB no conoce:** dile a la app que la busque como la canción original. Abre `machinery\corrections.py` con el Bloc de notas y agrega una línea a `LYRICS_LOOKUP_AS`, siguiendo el ejemplo que está escrito ahí.
- **Las parodias, las canciones muy poco conocidas o los títulos guardados en otro alfabeto** pueden simplemente no estar en LRCLIB. La mayoría de los reproductores (Musicolet también) permiten agregar la letra a mano.

Una línea roja que dice **"ERROR al contactar LRCLIB"** significa un problema de red. No se escribe nada y la canción se vuelve a intentar la próxima vez.

---

## 11. Revisar la biblioteca

**Revisar biblioteca…** lee todas las canciones de tu carpeta de música y muestra un informe. Leer no cambia nada. Muestra:

- **Canciones que también están en la carpeta de una lista**: el mismo video en la carpeta principal y dentro de la carpeta de una lista (pasa cuando descargaste una canción sola y después dentro de una lista).
- canciones cuya portada no es cuadrada;
- canciones sin recortar, sin volumen igualado o sin letra: presiona **Recortar silencio**, **Igualar volumen** o **Agregar letras**;
- canciones sin portada (el video no tenía imagen, o la canción no vino de esta app);
- canciones que no se pueden leer (probablemente dañadas: descárgalas de nuevo).

Dos botones del informe pueden arreglar cosas por ti:

- **Enviar … a la Papelera de reciclaje**: quita las copias de la **carpeta principal** de las canciones que están en la carpeta de una lista. La copia de la lista se queda, así que la lista sigue completa. La app pregunta primero, y puedes recuperarlas desde la Papelera de reciclaje. No se vuelven a descargar.
- **Hacer … cuadrada(s)**: hace cuadradas esas portadas. El sonido no se toca.

El informe también se escribe en el registro.

---

## 12. Corregir un nombre equivocado

1. Abre `machinery\corrections.py` con el Bloc de notas. Cerca del inicio, entre `NAME_FIXES = {` y `}`, agrega una entrada por canción, así:

   ```
   "Nombre actual exactamente como está.mp3":
       ("Artista - Título.mp3", "Artista", "Título"),
   ```

   Copia el nombre actual desde el Explorador de archivos (selecciona el archivo, presiona **F2** y luego **Ctrl+C**) para que coincida exactamente. Los nombres de archivo no pueden contener `\ / : * ? " < > |`; el artista y el título sí. Guarda el archivo.

2. Abre PowerShell **en la carpeta de la app**. En el Explorador de archivos, abre la carpeta, haz clic en la barra de direcciones, escribe `powershell` y presiona **Enter**. Luego ejecuta:

   ```
   python -m machinery fix-names
   ```

3. Te muestra lo que va a hacer y no cambia nada hasta que escribas **s** (o **y**) y presiones Enter.

Es bueno saber:

- Encuentra la canción en `music\` y en todas las carpetas de listas.
- Cambia el nombre del archivo, y el artista y título guardados dentro del MP3. El sonido, la portada, la letra y todo lo demás se quedan igual.
- También sirve para corregir mayúsculas, para que todas las canciones de una banda muestren el mismo nombre. Si no, los reproductores pueden mostrar "La Banda" y "La banda" como dos artistas distintos.
- Para cambiar solo el artista y el título dentro del MP3, usa el mismo nombre de archivo en los dos lados.
- Las entradas ya aplicadas pueden quedarse en la lista. Aparecen como "ya corregido".

Después de corregir nombres, presiona **Agregar letras**: las canciones cuya letra no se encontró con el nombre equivocado tienen otra oportunidad.

---

## 13. Cuando algo sale mal

**Un mensaje dice "No hay conexión a internet".**
La app necesita internet para descargar canciones, letras y actualizaciones, y no pudo llegar al sitio web. Revisa que la computadora esté conectada (Wi-Fi o cable) y que las páginas web abran en tu navegador, e inténtalo de nuevo. Si la conexión se corta a mitad de una tarea, el registro y la línea de estado lo dicen: vuelve a ejecutar la tarea cuando regrese y seguirá donde se quedó. Recortar el silencio, Igualar volumen y Revisar biblioteca funcionan sin internet.

**La app dice que falta un complemento de Python.**
Ejecuta el comando del [Paso 3](#paso-3-instala-los-complementos-de-python):
`python -m pip install -U "yt-dlp[default]" mutagen numpy sv-ttk`
En la versión instalada, la app ofrece descargarlos: presiona **Sí** (con internet conectado).

**PowerShell dice que "python" no se reconoce.**
Instala Python ([Paso 2](#paso-2-instala-python)) y luego cierra PowerShell y ábrelo de nuevo. Si sigue fallando, abre **Python Install Manager** desde el menú Inicio y acepta sus sugerencias, o escribe `py` en lugar de `python`.

**Una línea roja dice "PROBLEMA: No se encontró ffmpeg" o "No se encontró deno".**
Falta la carpeta `bin` junto a `songs download.pyw`, o está incompleta. Vuelve a extraer el ZIP de la [página de versiones](https://github.com/Burjand/download-songs/releases/latest) (o, en la versión instalada, vuelve a ejecutar el instalador). Si usas el código en lugar del ZIP, instálalos como se explica en [Usar el código en su lugar](#usar-el-código-en-su-lugar). Después cierra y vuelve a abrir la app.

**Una línea naranja arriba dice que yt-dlp es viejo.**
Presiona **Actualizar ahora** y después cierra y vuelve a abrir la app. La mayoría de los problemas de descarga vienen de un yt-dlp viejo.

**Advertencias que dicen "Signature solving failed" o "n challenge solving failed".**
No las ignores: significan que YouTube cambió algo y las canciones pueden descargarse con **peor calidad**, muy lento o no descargarse.
1. Presiona **⚙ Opciones → Actualizar yt-dlp** y luego cierra y vuelve a abrir la app.
2. Revisa que tengas la versión más nueva de la app: cada versión de la página de versiones trae un Deno al día. (Si instalaste Deno tú mismo, `deno --version` debe mostrar 2.3.0 o más nuevo; actualízalo con `winget upgrade --id DenoLand.Deno -e`.)
3. Vuelve a descargar las canciones afectadas (siguiente problema). En el registro de esa ejecución, una línea como `[info] <código>: Downloading 1 format(s): 251` indica la calidad: **251** o **140** es lo normal; cualquier otro número es peor.

**Descargar una canción otra vez** (mala calidad, dañada o recortada de más):
1. Borra la canción de `music\`.
2. Abre `machinery\data\downloaded.txt` con el Bloc de notas y borra la línea con su código de video (`youtube <código>`). Si venía de una lista, la línea está en el archivo de esa lista dentro de `machinery\data\playlist_archives\`.
3. Descárgala otra vez: pega su enlace o presiona **Descargar lista**.

**Muchas descargas fallan a la vez** ("Sign in to confirm you're not a bot", "HTTP Error 403", "Requested format is not available").
Primero presiona **⚙ Opciones → Actualizar yt-dlp**. Si sigue pasando, espera un rato y alarga la pausa entre descargas. Volver a ejecutar una tarea siempre es seguro.

**Una línea naranja del registro menciona "settings.json".**
El archivo de ajustes se editó a mano (o está dañado) y uno de sus valores no es válido. La app usa en su lugar el valor predeterminado, así que nada se rompe. Para corregirlo del todo, abre **⚙ Opciones**, revisa los valores y presiona **Guardar**.

**Algunos enlaces fallaron.**
Presiona **↻ Reintentar enlaces fallidos** (o **Descargar lista** otra vez). Si uno sigue fallando, normalmente el video es privado, fue borrado, tiene restricción de edad o está bloqueado en tu país.

**Una búsqueda (`? Artista - Canción`) eligió el video equivocado.**
En `links.txt`, cambia esa línea por el enlace correcto. Borra la canción equivocada y vuelve a descargar.

**Una canción suena demasiado baja o demasiado fuerte.**
Presiona **Igualar volumen**. Si quieres todas las canciones más suaves o más fuertes, cambia **Volumen objetivo** en Opciones y presiónalo otra vez. Para regresar todas las canciones a su volumen original: `python -m machinery volume --undo`.

**Una canción tiene un nombre equivocado.**
Ver [Corregir un nombre equivocado](#12-corregir-un-nombre-equivocado).

**El recorte dejó siseo o ruido en los extremos.**
En Opciones, pon "Silencio por debajo de" en -40. Luego, en PowerShell en la carpeta de la app, vuelve a recortar esa canción:
`python -m machinery trim --redo --input "music\Artista - Canción.mp3"`

**El recorte cortó parte de una entrada o un final suaves.**
En Opciones, pon "Silencio por debajo de" en -60 y conserva 1.0 segundo después. Luego vuelve a descargar esa canción (ver arriba).

**La ventana no se abre o se cierra de inmediato.**
Abre PowerShell en la carpeta de la app y ejecuta `python "songs download.pyw"`: ahí aparece cualquier mensaje de error. Los archivos de `machinery\data\logs\` también muestran qué hicieron las últimas tareas.

---

## 14. Para usuarios avanzados: la línea de comandos

Todo lo que hacen los botones también se puede ejecutar desde PowerShell, por ejemplo para automatizarlo. Los comandos usan las mismas opciones e idioma que la app. Abre PowerShell **en la carpeta de la app** (la que tiene `songs download.pyw`).

*En la versión instalada (Opción A),* la carpeta de la app es `%LOCALAPPDATA%\Programs\Songs download\app`, y en lugar de `python` escribes `..\python\python.exe`, por ejemplo `..\python\python.exe -m machinery check`.


```
python -m machinery download        igual que "Descargar lista"
python -m machinery trim            igual que "Recortar silencio"
python -m machinery volume          igual que "Igualar volumen"
python -m machinery lyrics          igual que "Agregar letras"
python -m machinery check           igual que "Revisar biblioteca" (solo el informe)
python -m machinery fix-names       ver "Corregir un nombre equivocado"
```

Opciones extra:

```
python -m machinery download --retry-failed
    solo los enlaces que fallaron la última vez
python -m machinery trim --dry-run
    solo muestra lo que haría; no cambia nada
python -m machinery trim --threshold -40 --keep-before 0.1 --keep-after 1.0
    otros ajustes de recorte, solo para esta vez
python -m machinery trim --redo
    vuelve a recortar las canciones ya recortadas
python -m machinery trim --input "music\Artista - Canción.mp3"
    una canción (o una carpeta)
python -m machinery trim --input "D:\Canciones" --output "D:\Canciones recortadas"
    cualquier carpeta, guardando las copias recortadas en otro lugar
python -m machinery lyrics --dry-run
    solo busca e informa
python -m machinery lyrics --input "music\Artista - Canción.mp3" --redo
    reemplaza la letra de UNA canción (si no encuentra nada, se conserva la anterior)
python -m machinery volume --target -16 --dry-run
    muestra qué haría igualar a otro objetivo; no cambia nada
python -m machinery volume --undo
    regresa todas las canciones a su volumen original
python -m machinery check --square-covers --remove-copies
    el informe y después los dos arreglos (sin preguntar)
```

Agrega `--help` a cualquier comando para ver todas sus opciones.

---

## 15. Qué hay en la carpeta

**La versión ZIP** guarda todo en la carpeta que extrajiste:

```
songs download.pyw   la app: haz doble clic en ella
LEEME.md             este manual
README.md            este manual en inglés
LICENSE              la licencia (ver "Acerca de")
links.txt            tus enlaces, uno por línea (se crea la primera vez)
music\               tus canciones; cada lista tiene su propia carpeta (con un archivo .m3u8)
bin\                 ffmpeg, ffprobe y Deno, los programas de apoyo, y dónde están sus licencias
machinery\           todo lo que la app necesita para funcionar
```

Nunca necesitas abrir `machinery`, pero no la borres. Dentro hay:

- **`data\`** guarda tus ajustes y registros. Se crea sola y es personal:
  - `settings.json`: tus opciones, tu idioma y dónde estaba la ventana;
  - `downloaded.txt` y `playlist_archives\`: qué canciones ya se descargaron. **Consérvalos:** gracias a ellos la app omite lo que ya está hecho;
  - `failed.txt`: enlaces que fallaron en el último "Descargar lista" (lo que usa **↻ Reintentar enlaces fallidos**);
  - `lyrics_not_found.txt`: canciones sin letra tras la última búsqueda;
  - `logs\`: un registro por tarea, se borran a los 7 días;
  - `temp\`: archivos de trabajo durante la descarga (normalmente vacía).
- **`corrections.py`** guarda tus correcciones hechas a mano (secciones 10 y 12).
- **El resto** es el programa en sí (`core\` descarga, busca, recorta, iguala el volumen, busca letras y revisa la biblioteca; `gui\` es la ventana; `cli\` es la línea de comandos; `i18n\` guarda los textos en los dos idiomas).

**La versión instalada** guarda tus cosas donde puedes encontrarlas, y el programa fuera de tu camino:

```
Música\Songs download\                 (o la carpeta que elegiste al instalar)
    links.txt                           tus enlaces
    music\                              tus canciones
AppData\Local\Songs download\data\     ajustes, historiales de descarga, registros (lo que guarda data\ arriba)
AppData\Local\Programs\Songs download\ el programa: su propio Python, ffmpeg y Deno
```

El botón **?** muestra estos lugares en tu computadora. Una actualización reemplaza toda la carpeta del programa, así que si usas `corrections.py` (secciones 10 y 12), guarda una copia de tus entradas.

### Para desarrolladores

Consigue el código con `git clone https://github.com/Burjand/download-songs.git` e instala ffmpeg y Deno como en [Usar el código en su lugar](#usar-el-código-en-su-lugar): el código no los trae. (El ZIP de cada versión deja fuera las pruebas y las herramientas de compilación, lo que decide `.gitattributes`, y agrega la carpeta `bin`.) Cada carpeta y archivo dentro de `machinery` empieza con una explicación breve de lo que hace; `machinery\__init__.py` es el resumen general.

Las pruebas automáticas revisan toda la app (reglas de nombres, elección en las búsquedas, ajustes, traducciones, recorte, cambios de volumen, portadas, la revisión de la biblioteca, descargas desde un servidor de prueba local, la línea de comandos y la ventana) sin tocar tus canciones ni necesitar internet. Ejecútalas desde la carpeta de la app:

```
python -m pip install pytest
python -m pytest machinery
```

La ejecución completa tarda menos de un minuto. `python -m pytest machinery -m "not slow and not gui"` ejecuta solo las rápidas. Más detalles en `machinery\tests\__init__.py`.

**En GitHub** (la pestaña **Actions**), las pruebas se ejecutan solas en Windows, con Python 3.12, 3.13 y 3.14, después de cada push. Una ✗ roja junto a un commit significa que algo se rompió.

**Publicar una versión:**

1. En `machinery\__init__.py`, pon `__version__` (por ejemplo `1.1.0`).
2. En `CHANGELOG.md`, describe los cambios bajo `## 1.1.0 (<fecha de hoy>)`. Las pruebas exigen que esa sección exista.
3. Haz commit, y después crea y sube la etiqueta: `git tag v1.1.0` y `git push origin v1.1.0`.

GitHub entonces ejecuta las pruebas, construye el instalador y el ZIP (`tools\build_release.py`, `installer\songs-download.iss`) y los publica como una versión, con esa sección del CHANGELOG como notas. Se niega si la etiqueta, la versión y el CHANGELOG no coinciden. Para probar una construcción sin publicarla, usa **Actions → Release → Run workflow** y descarga los archivos desde la página de esa ejecución.

---

## 16. Acerca de

**Úsala con responsabilidad.** Los Términos de Servicio de YouTube solo permiten descargar con las funciones del propio YouTube. Descargar tus propios videos o música con licencia libre está bien; para todo lo demás, tú eres responsable de cómo usas este programa.

**Hecha con** [yt-dlp](https://github.com/yt-dlp/yt-dlp) (descarga), [ffmpeg](https://ffmpeg.org) y [Deno](https://deno.com) (programas de apoyo), [mutagen](https://github.com/quodlibet/mutagen) (información de las canciones), [numpy](https://numpy.org) (detección del silencio), [Sun Valley ttk theme](https://github.com/rdbende/Sun-Valley-ttk-theme) (el aspecto de la ventana), y letras de [LRCLIB](https://lrclib.net).

**Licencia.** Este programa es software libre bajo la Licencia Pública General Affero de GNU v3. Ver [LICENSE](LICENSE). El ZIP de cada versión y el instalador también incluyen FFmpeg (GNU GPL v3) y Deno (MIT), y el instalador incluye Python; `bin\THIRD-PARTY-NOTICES.txt` dice dónde están sus licencias y su código fuente. yt-dlp y los demás paquetes de Python no vienen incluidos: se descargan de PyPI al instalar (lo hace el instalador, o el comando del Paso 3).
