r"""
help_texts.py - the text of the ? window, in English and Spanish.

Whole documents rather than single phrases, so they live here instead of in
i18n/es.py. {version}, {days} and {requirements} are filled in by
help_text(): the requirements part differs between the ZIP version (what
to install by hand) and the installed one (where things are). Keep the
English and Spanish versions in step when you change one.
"""

from .. import __version__, paths
from ..i18n import T, language
from ..logfiles import LOG_KEEP_DAYS
from ..requirements import PIP_COMMAND, PROGRAMS, PYTHON_PACKAGES

HELP_EN = """SONGS DOWNLOAD {version}

HOW TO USE

1. Put your links in links.txt (next to "songs download.pyw"), one per line:
   "Edit links" opens it in Notepad. Song links and playlist links can be
   mixed. Lines starting with # are ignored. "Choose…" uses another .txt
   file; "Default" goes back to links.txt.

   No link? Write the song's name on a line that starts with a question mark:
       ? Artist - Song
   The app searches YouTube and downloads the best match, preferring the
   artist's official audio and videos whose title says "audio" or "lyrics"
   (no video scenes). Afterwards it replaces the line with the link it
   found, so the same video is used next time. The log shows which video
   it picked.

2. Press "Do everything": it downloads every link, trims the silence at the
   start and end of each song, evens out the volume, and adds the lyrics.
   Or use one step at a time:
     Download list   only download (new songs only; already downloaded ones
                     are skipped)
     Trim silence    cut the silence of songs not trimmed yet
     Even volume     make every song about equally loud
     Add lyrics      add lyrics to songs that don't have them yet

3. Or type into the box at the top: a link, or "? Artist - Song", then
   Download (or Enter). Right-click the box to paste. Tick the box below it
   to give that song the whole treatment.

4. Your songs end up in the music folder (button "Open music folder").
   A playlist link creates a subfolder named after the playlist.

5. "↻ Retry failed links" downloads again only the links that failed last
   time. "Check library…" lists what still needs doing (see below).

6. While a long task runs you can use other windows: when it ends, the
   app's taskbar button flashes and Windows plays its sound. The window
   opens next time where you left it, with the same size.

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
   Each playlist folder also gets a playlist file ("<name>.m3u8") with the
   songs in YouTube's order; music players such as Musicolet can import it.

EVEN VOLUME
   Uploads differ a lot in loudness. "Even volume" measures each song and
   makes it about as loud as the target in Options (-14 LUFS, like YouTube
   and Spotify). It changes the MP3's own volume setting, so there is no
   quality loss and every player hears the change. A quiet song is only
   raised as far as it can go without distorting. It can be undone:
       python -m machinery volume --undo

CHECK LIBRARY
   Reads every song (changes nothing) and lists: songs that are both in the
   main folder and in a playlist folder, songs without lyrics, not trimmed,
   not evened, without a cover, or with a cover that isn't square. Two
   buttons can fix things: send the main-folder copies to the Recycle Bin
   (the playlist copy stays), and make the covers square.

CANCEL
   Cancel stops at a safe point: immediately while downloading or waiting,
   after the current file while converting, trimming or tagging. Nothing is
   left half-written; running the same task again continues where it stopped.

LOG
   The log shows what happens under the hood: yt-dlp's own messages (grey),
   saved songs (green), warnings (orange) and errors (red). Right-click it to
   copy lines (e.g. an error message, to ask for help). Every run is also
   saved in machinery\\data\\logs; logs older than {days} days are deleted
   automatically. If the status line says "Complete: …", read the orange/red lines.

OPTIONS (⚙)
   Music folder name, file names ("Artist - Song" or "Song"), pause between
   downloads, adding pasted links to links.txt, square covers, silence
   threshold, how much silence to keep, evening the volume and its target,
   replacing lyrics, and the "Update yt-dlp" button.

{requirements}

COMMON PROBLEMS
   • An orange line at the top says yt-dlp is old: press "Update now", then
     close and reopen the app. Old versions cause most download failures.
   • "Signature solving failed" / "n challenge solving failed", or many
     downloads failing at once: YouTube changed something. Press
     Options → Update yt-dlp, then reopen the app. These warnings can mean
     worse audio: delete that song, remove its line from
     machinery\\data\\downloaded.txt, and download it again.
   • A song has a wrong name: list the fix in machinery\\corrections.py and
     run  python -m machinery fix-names  (see "Fixing a wrong name" in README.md).
   • Songs without lyrics are listed in machinery\\data\\lyrics_not_found.txt.
   • A link keeps failing: it's usually private, deleted or region-locked.
   • A "? search" picked the wrong video: replace that line in links.txt with
     the right link, delete the wrong song, and download again.

Everything else (program files, settings, download records, logs) lives in
machinery\\. The full manual, including how to install everything from
scratch, is README.md next to "songs download.pyw" (button "Open README").
"""

HELP_ES = """DESCARGA DE CANCIONES {version}

CÓMO SE USA

1. Pon tus enlaces en links.txt (junto a "songs download.pyw"), uno por
   línea: "Editar enlaces" lo abre en el Bloc de notas. Puedes mezclar
   enlaces de canciones y de listas de reproducción. Las líneas que empiezan
   con # se ignoran. "Elegir…" usa otro archivo .txt; "Predeterminado"
   vuelve a links.txt.

   ¿No tienes el enlace? Escribe el nombre de la canción en una línea que
   empiece con signo de interrogación:
       ? Artista - Canción
   La app busca en YouTube y descarga el mejor resultado: prefiere el audio
   oficial del artista y los videos cuyo título dice "audio" o "letra" (sin
   escenas de video). Después cambia la línea por el enlace que encontró,
   para usar el mismo video la próxima vez. El registro muestra qué video
   eligió.

2. Presiona "Hacer todo": descarga todos los enlaces, recorta el silencio al
   inicio y al final de cada canción, iguala el volumen y agrega la letra.
   O usa un paso a la vez:
     Descargar lista     solo descarga (solo canciones nuevas; las que ya se
                         descargaron se omiten)
     Recortar silencio   recorta el silencio de las canciones que aún no se
                         han recortado
     Igualar volumen     deja todas las canciones con un volumen parecido
     Agregar letras      agrega la letra a las canciones que aún no la tienen

3. O escribe en el cuadro de arriba: un enlace, o "? Artista - Canción", y
   presiona Descargar (o Enter). Haz clic derecho en el cuadro para pegar.
   Marca la casilla de abajo para darle a esa canción el tratamiento completo.

4. Tus canciones quedan en la carpeta de música (botón "Abrir carpeta de
   música"). Un enlace de lista de reproducción crea una subcarpeta con el
   nombre de la lista.

5. "↻ Reintentar enlaces fallidos" vuelve a descargar solo los enlaces que
   fallaron la última vez. "Revisar biblioteca…" muestra lo que falta (abajo).

6. Mientras una tarea larga trabaja puedes usar otras ventanas: cuando
   termina, el botón de la app en la barra de tareas parpadea y Windows
   reproduce su sonido. La ventana se abre la próxima vez donde la dejaste,
   con el mismo tamaño.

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
   Cada carpeta de lista también recibe un archivo de lista ("<nombre>.m3u8")
   con las canciones en el orden de YouTube; reproductores como Musicolet
   pueden importarlo.

IGUALAR VOLUMEN
   Los videos suben con volúmenes muy distintos. "Igualar volumen" mide cada
   canción y la deja con un volumen parecido al objetivo de Opciones (-14
   LUFS, como YouTube y Spotify). Cambia el ajuste de volumen del propio MP3:
   no pierde calidad y cualquier reproductor oye el cambio. Una canción baja
   solo se sube hasta donde no se distorsiona. Se puede deshacer:
       python -m machinery volume --undo

REVISAR BIBLIOTECA
   Lee todas las canciones (no cambia nada) y muestra: canciones que están en
   la carpeta principal y también en la carpeta de una lista, canciones sin
   letra, sin recortar, sin volumen igualado, sin portada o con una portada
   que no es cuadrada. Dos botones pueden arreglarlo: enviar a la Papelera de
   reciclaje las copias de la carpeta principal (la copia de la lista se
   queda) y hacer cuadradas las portadas.

CANCELAR
   Cancelar se detiene en un punto seguro: de inmediato mientras descarga o
   espera, y al terminar el archivo actual mientras convierte, recorta o
   escribe etiquetas. Nada queda a medio escribir; al volver a ejecutar la
   misma tarea, continúa donde se quedó.

REGISTRO
   El registro muestra lo que pasa por dentro: los mensajes de yt-dlp (en
   gris, y en inglés porque vienen del propio yt-dlp), las canciones guardadas
   (verde), las advertencias (naranja) y los errores (rojo). Haz clic derecho
   en él para copiar líneas (por ejemplo, un mensaje de error para pedir ayuda). Cada ejecución se
   guarda también en machinery\\data\\logs; los registros de más de {days}
   días se borran solos. Si la línea de estado dice "Completado: …", lee las
   líneas naranjas y rojas.

OPCIONES (⚙)
   Nombre de la carpeta de música, nombres de archivo ("Artista - Canción" o
   "Canción"), pausa entre descargas, agregar a links.txt los enlaces pegados,
   portadas cuadradas, umbral de silencio, cuánto silencio conservar, igualar
   el volumen y su objetivo, reemplazar letras, y el botón "Actualizar yt-dlp".

{requirements}

PROBLEMAS FRECUENTES
   • Una línea naranja arriba dice que yt-dlp es viejo: presiona "Actualizar
     ahora" y después cierra y vuelve a abrir la app. Las versiones viejas
     causan la mayoría de las descargas fallidas.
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
   • Una "? búsqueda" eligió el video equivocado: cambia esa línea de
     links.txt por el enlace correcto, borra la canción equivocada y vuelve a
     descargar.

Todo lo demás (archivos del programa, ajustes, historiales de descarga y
registros) está en machinery\\. El manual completo, con la instalación desde
cero, es LEEME.md, junto a "songs download.pyw" (botón "Abrir LEEME").
"""


# The ZIP version: what to install by hand
REQUIREMENTS_EN = """REQUIREMENTS
   Python packages:
{packages}
   (yt-dlp-ejs, installed with yt-dlp[default], works together with Deno to
    solve YouTube's JavaScript challenges.)

   Install or update all of them at once (PowerShell):
       {pip}

   Programs: ffmpeg, ffprobe and Deno come in the "bin" folder of the ZIP
   from the Releases page. Only if that folder is missing (for example, in
   the code from the green "Code" button), install them, then close and
   reopen the app:
{programs}
   Deno must be version 2.3.0 or newer (check with: deno --version)."""

REQUIREMENTS_ES = """REQUISITOS
   Paquetes de Python:
{packages}
   (yt-dlp-ejs, que se instala con yt-dlp[default], trabaja junto con Deno
    para resolver los retos de JavaScript de YouTube.)

   Instalar o actualizar todos a la vez (PowerShell):
       {pip}

   Programas: ffmpeg, ffprobe y Deno vienen en la carpeta "bin" del ZIP de
   la página de Releases. Solo si falta esa carpeta (por ejemplo, en el
   código del botón verde "Code"), instálalos y después cierra y vuelve a
   abrir la app:
{programs}
   Deno debe ser la versión 2.3.0 o una más nueva (revísalo con: deno --version)."""

# The installed version: everything came with the installer
INSTALLED_REQUIREMENTS_EN = """INSTALLATION
   Python, ffmpeg and Deno came with the installer; yt-dlp and the other
   Python parts were downloaded from PyPI while installing. When yt-dlp
   gets old, an orange line at the top offers to update it. Your songs and links.txt are in:
       {library}
   Settings, download records and logs are in:
       {data}
   Uninstalling (Windows Settings → Apps) never deletes your songs."""

INSTALLED_REQUIREMENTS_ES = """INSTALACIÓN
   Python, ffmpeg y Deno vinieron con el instalador; yt-dlp y las demás
   partes de Python se descargaron de PyPI al instalar. Cuando yt-dlp se
   vuelve viejo, una línea naranja arriba ofrece actualizarlo. Tus canciones y links.txt están en:
       {library}
   Los ajustes, los historiales de descarga y los registros están en:
       {data}
   Desinstalar (Configuración de Windows → Aplicaciones) nunca borra tus
   canciones."""


def help_text() -> str:
    """The help, in the current language, with the requirements filled in."""
    es = language() == "es"
    if paths.INSTALLED:
        requirements = (INSTALLED_REQUIREMENTS_ES if es else INSTALLED_REQUIREMENTS_EN).format(
            library=paths.ROOT, data=paths.DATA)
    else:
        packages = "\n".join(f"   • {pip:<18} {T(why)}" for name, pip, why in PYTHON_PACKAGES
                             if name != "yt_dlp_ejs")
        programs = "\n".join(f"   • {name:<8} {T(why)}\n       {cmd}" for name, cmd, why in PROGRAMS)
        requirements = (REQUIREMENTS_ES if es else REQUIREMENTS_EN).format(
            packages=packages, programs=programs, pip=PIP_COMMAND)
    template = HELP_ES if es else HELP_EN
    return template.format(days=LOG_KEEP_DAYS, requirements=requirements, version=__version__)
