r"""
help_texts.py - the text of the ? window, in English and Spanish.

Whole documents rather than single phrases, so they live here instead of in
i18n/es.py. {days}, {packages}, {programs} and {pip} are filled in by
help_text(). Keep both versions in step when you change one.
"""

from ..i18n import T, language
from ..logfiles import LOG_KEEP_DAYS
from ..requirements import PIP_COMMAND, PROGRAMS, PYTHON_PACKAGES

HELP_EN = """HOW TO USE

1. Put your links in links.txt (next to "songs download.pyw"), one per line.
   Song links and playlist links can be mixed. Lines starting with # are
   ignored. "Choose…" uses another .txt file; "Default" goes back to links.txt.

2. Press "Do everything": it downloads every link, trims the silence at the
   start and end of each song, and adds the lyrics.
   Or use one step at a time:
     Download list   only download (new songs only; already downloaded ones
                     are skipped)
     Trim silence    cut the silence of songs not trimmed yet
     Add lyrics      add lyrics to songs that don't have them yet

3. Or paste a single link and press Download (or Enter). Tick "also trim and
   add lyrics" to give that song the whole treatment.

4. Your songs end up in the music folder (button "Open music folder").
   A playlist link creates a subfolder named after the playlist.

LANGUAGE
   The "Español" button next to "⚙ Options" switches the whole app to
   Spanish, and back ("English"). Your choice is remembered; the first time,
   the app follows the language of Windows. The manual exists in both
   languages: README.md (English) and LEEME.md (Spanish).

PLAYLISTS
   A playlist link is the playlist's own page (youtube.com/playlist?list=…).
   A link to a song you opened INSIDE a playlist (watch?v=…&list=…) downloads
   only that song. Keeping a playlist link in links.txt keeps it in sync:
   songs added to it on YouTube are downloaded next time.

CANCEL
   Cancel stops at a safe point: immediately while downloading or waiting,
   after the current file while converting, trimming or tagging. Nothing is
   left half-written; running the same task again continues where it stopped.

LOG
   The log shows what happens under the hood: yt-dlp's own messages (grey),
   saved songs (green), warnings (orange) and errors (red). Every run is also
   saved in machinery\\data\\logs; logs older than {days} days are deleted
   automatically. If the status line says "Complete: …", read the orange/red lines.

OPTIONS (⚙)
   Music folder name, file names ("Artist - Song" or "Song"), pause between
   downloads, silence threshold, how much silence to keep, replacing lyrics,
   adding pasted links to links.txt, and the "Update yt-dlp" button.

REQUIREMENTS
   Python packages:
{packages}
   (yt-dlp-ejs, installed with yt-dlp[default], works together with Deno to
    solve YouTube's JavaScript challenges.)

   Install or update all of them at once (PowerShell):
       {pip}

   Programs (then close and reopen the app):
{programs}
   Deno must be version 2.3.0 or newer (check with: deno --version).

COMMON PROBLEMS
   • "Signature solving failed" / "n challenge solving failed", or many
     downloads failing at once: YouTube changed something. Press
     Options → Update yt-dlp, then reopen the app. These warnings can mean
     worse audio: delete that song, remove its line from
     machinery\\data\\downloaded.txt, and download it again.
   • A song has a wrong name: list the fix in machinery\\corrections.py and
     run  python -m machinery fix-names  (see "Fixing a wrong name" in README.md).
   • Songs without lyrics are listed in machinery\\data\\lyrics_not_found.txt.
   • A link keeps failing: it's usually private, deleted or region-locked.

Everything else (program files, settings, download records, logs) lives in
machinery\\. The full manual, including how to install everything from
scratch, is README.md next to "songs download.pyw" (button "Open README").
"""

HELP_ES = """CÓMO SE USA

1. Pon tus enlaces en links.txt (junto a "songs download.pyw"), uno por
   línea. Puedes mezclar enlaces de canciones y de listas de reproducción.
   Las líneas que empiezan con # se ignoran. "Elegir…" usa otro archivo
   .txt; "Predeterminado" vuelve a links.txt.

2. Presiona "Hacer todo": descarga todos los enlaces, recorta el silencio al
   inicio y al final de cada canción y agrega la letra.
   O usa un paso a la vez:
     Descargar lista     solo descarga (solo canciones nuevas; las que ya se
                         descargaron se omiten)
     Recortar silencio   recorta el silencio de las canciones que aún no se
                         han recortado
     Agregar letras      agrega la letra a las canciones que aún no la tienen

3. O pega un solo enlace y presiona Descargar (o Enter). Marca "también
   recortar y agregar letras" para darle a esa canción el tratamiento completo.

4. Tus canciones quedan en la carpeta de música (botón "Abrir carpeta de
   música"). Un enlace de lista de reproducción crea una subcarpeta con el
   nombre de la lista.

IDIOMA
   El botón "English", junto a "⚙ Opciones", cambia toda la app a inglés, y
   de vuelta ("Español"). Tu elección se recuerda; la primera vez, la app usa
   el idioma de Windows. El manual está en los dos idiomas: LEEME.md
   (español) y README.md (inglés).

LISTAS DE REPRODUCCIÓN
   Un enlace de lista es la página de la propia lista
   (youtube.com/playlist?list=…). Un enlace a una canción que abriste DENTRO
   de una lista (watch?v=…&list=…) descarga solo esa canción. Si dejas el
   enlace de una lista en links.txt, su carpeta se mantiene al día: las
   canciones que se agreguen a la lista en YouTube se descargan la próxima vez.

CANCELAR
   Cancelar se detiene en un punto seguro: de inmediato mientras descarga o
   espera, y al terminar el archivo actual mientras convierte, recorta o
   escribe etiquetas. Nada queda a medio escribir; al volver a ejecutar la
   misma tarea, continúa donde se quedó.

REGISTRO
   El registro muestra lo que pasa por dentro: los mensajes de yt-dlp (en
   gris, y en inglés porque vienen del propio yt-dlp), las canciones guardadas
   (verde), las advertencias (naranja) y los errores (rojo). Cada ejecución se
   guarda también en machinery\\data\\logs; los registros de más de {days}
   días se borran solos. Si la línea de estado dice "Completado: …", lee las
   líneas naranjas y rojas.

OPCIONES (⚙)
   Nombre de la carpeta de música, nombres de archivo ("Artista - Canción" o
   "Canción"), pausa entre descargas, umbral de silencio, cuánto silencio
   conservar, reemplazar letras, agregar a links.txt los enlaces pegados, y el
   botón "Actualizar yt-dlp".

REQUISITOS
   Paquetes de Python:
{packages}
   (yt-dlp-ejs, que se instala con yt-dlp[default], trabaja junto con Deno
    para resolver los retos de JavaScript de YouTube.)

   Instalar o actualizar todos a la vez (PowerShell):
       {pip}

   Programas (después cierra y vuelve a abrir la app):
{programs}
   Deno debe ser la versión 2.3.0 o una más nueva (revísalo con: deno --version).

PROBLEMAS FRECUENTES
   • "Signature solving failed" / "n challenge solving failed", o muchas
     descargas fallando a la vez: YouTube cambió algo. Presiona
     Opciones → Actualizar yt-dlp y vuelve a abrir la app. Estas advertencias
     pueden significar peor audio: borra esa canción, quita su línea de
     machinery\\data\\downloaded.txt y descárgala de nuevo.
   • Una canción tiene un nombre equivocado: anota la corrección en
     machinery\\corrections.py y ejecuta  python -m machinery fix-names
     (ver "Corregir un nombre equivocado" en LEEME.md).
   • Las canciones sin letra aparecen en machinery\\data\\lyrics_not_found.txt.
   • Un enlace sigue fallando: casi siempre es privado, fue borrado o está
     bloqueado en tu país.

Todo lo demás (archivos del programa, ajustes, historiales de descarga y
registros) está en machinery\\. El manual completo, con la instalación desde
cero, es LEEME.md, junto a "songs download.pyw" (botón "Abrir LEEME").
"""


def help_text() -> str:
    """The help, in the current language, with the requirement lists filled in."""
    packages = "\n".join(f"   • {pip:<18} {T(why)}" for name, pip, why in PYTHON_PACKAGES
                         if name != "yt_dlp_ejs")
    programs = "\n".join(f"   • {name:<8} {T(why)}\n       {cmd}" for name, cmd, why in PROGRAMS)
    template = HELP_ES if language() == "es" else HELP_EN
    return template.format(days=LOG_KEEP_DAYS, packages=packages, programs=programs, pip=PIP_COMMAND)
