"""
es.py - the Spanish texts. The key is the English text, exactly as it appears
in the code; the value is its Spanish version.

To change a Spanish text: edit the value, keep every {name} placeholder.
To add a text: wrap the English text in T("...") in the code, then add its
line here (a missing line just shows the English text).
"""

ES = {
    # --- the window -------------------------------------------------------
    "Songs download": "Descarga de canciones",
    "⚙  Options": "⚙  Opciones",
    "Links file:": "Archivo de enlaces:",
    "  (default)": "  (predeterminado)",
    "Choose…": "Elegir…",
    "Default": "Predeterminado",
    "Link or search:": "Enlace o búsqueda:",
    "a YouTube link, or  ? Artist - Song": "un enlace de YouTube, o  ? Artista - Canción",
    "Download": "Descargar",
    "also trim and add lyrics": "también recortar y agregar letras",
    "also trim, even volume and add lyrics": "también recortar, igualar volumen y agregar letras",
    "Download list": "Descargar lista",
    "Trim silence": "Recortar silencio",
    "Even volume": "Igualar volumen",
    "Add lyrics": "Agregar letras",
    "▶   Do everything   (download → trim → lyrics)": "▶   Hacer todo   (descargar → recortar → letras)",
    "▶   Do everything   (download → trim → volume → lyrics)":
        "▶   Hacer todo   (descargar → recortar → volumen → letras)",
    "Do everything": "Hacer todo",
    "Download link": "Descargar enlace",
    "Download link + trim + lyrics": "Descargar enlace + recortar + letras",
    "Download link + trim + volume + lyrics": "Descargar enlace + recortar + volumen + letras",
    "↻  Retry failed links": "↻  Reintentar enlaces fallidos",
    "↻  Retry {n} failed link": "↻  Reintentar {n} enlace fallido",
    "↻  Retry {n} failed links": "↻  Reintentar {n} enlaces fallidos",
    "Retry failed links": "Reintentar enlaces fallidos",
    "Check library…": "Revisar biblioteca…",
    "Check library": "Revisar biblioteca",
    "Remove copies": "Quitar copias",
    "Square covers": "Portadas cuadradas",
    '"{words}" is not a link.\n\nSearch YouTube for it and download the best match?\n\n'
    "Tip: start with ? to search directly, e.g.  ? Artist - Song":
        '"{words}" no es un enlace.\n\n¿Buscarlo en YouTube y descargar el mejor resultado?\n\n'
        "Consejo: empieza con ? para buscar directamente, p. ej.  ? Artista - Canción",
    "Update yt-dlp": "Actualizar yt-dlp",
    "Ready": "Listo",
    "Done": "Terminado",
    "Cancelled": "Cancelado",
    "Total": "Total",
    "File": "Archivo",
    "Show log": "Mostrar registro",
    "Cancel": "Cancelar",
    "Open music folder": "Abrir carpeta de música",
    "Language: English": "Idioma: español",
    "Ready · version {app_version} · yt-dlp {version} · songs go to {folder}":
        "Listo · versión {app_version} · yt-dlp {version} · las canciones van a {folder}",
    "Deleted {n} log file older than {days} days.": "Se borró {n} registro de más de {days} días.",
    "Deleted {n} log files older than {days} days.": "Se borraron {n} registros de más de {days} días.",
    "The Windows 11 look needs sv-ttk:  {command}": "El aspecto de Windows 11 necesita sv-ttk:  {command}",
    "The Windows 11 look couldn't be loaded this time; the window uses the plain look. "
    "Close and reopen the app to try again.":
        "Esta vez no se pudo cargar el aspecto de Windows 11; la ventana usa el aspecto sencillo. "
        "Cierra y vuelve a abrir la app para intentarlo de nuevo.",
    "PROBLEM: ": "PROBLEMA: ",
    "# Paste one YouTube link per line (songs or playlists).\n"
    "# Or search by name: start the line with ?   for example:\n"
    "#     ? Artist - Song\n"
    "# Lines starting with # are ignored.\n":
        "# Pega un enlace de YouTube por línea (canciones o listas de reproducción).\n"
        "# O busca por nombre: empieza la línea con ?   por ejemplo:\n"
        "#     ? Artista - Canción\n"
        "# Las líneas que empiezan con # se ignoran.\n",
    "Choose the links file": "Elige el archivo de enlaces",
    "Text files": "Archivos de texto",
    "All files": "Todos los archivos",
    "The links file doesn't exist:\n{path}": "El archivo de enlaces no existe:\n{path}",
    "{name} has no links yet.\n\nPut one YouTube link per line, save it, and try again.":
        "{name} todavía no tiene enlaces.\n\n"
        "Pon un enlace de YouTube por línea, guarda el archivo y vuelve a intentarlo.",
    "This doesn't look like a YouTube link:\n\n{url}\n\nTry anyway?":
        "Esto no parece un enlace de YouTube:\n\n{url}\n\n¿Intentarlo de todos modos?",
    "Cancelling… (stopping at a safe point)": "Cancelando… (se detiene en un punto seguro)",
    "Cancelled by the user (stopped at a safe point).":
        "Cancelado por el usuario (se detuvo en un punto seguro).",
    "Unexpected error:": "Error inesperado:",
    "A task is running.\n\nCancel it and close? It stops at a safe point, and running it again "
    "continues where it stopped.":
        "Hay una tarea en curso.\n\n¿Cancelarla y cerrar? Se detiene en un punto seguro, y al "
        "volver a ejecutarla continúa donde se quedó.",
    "{app}: missing Python packages": "{app}: faltan paquetes de Python",
    "These packages are not installed:\n\n{names}\n\nOpen PowerShell and run:\n\n{command}\n\n"
    "Then open the app again.":
        "Estos paquetes no están instalados:\n\n{names}\n\nAbre PowerShell y ejecuta:\n\n{command}\n\n"
        "Luego vuelve a abrir la app.",

    # --- Help window ------------------------------------------------------
    "{app} · Help": "{app} · Ayuda",
    "Close": "Cerrar",
    "Open README": "Abrir LEEME",
    "Copy pip command": "Copiar comando pip",
    "Copied!": "¡Copiado!",

    # --- Options window ---------------------------------------------------
    "Options": "Opciones",
    "{app} · Options": "{app} · Opciones",
    "Downloads": "Descargas",
    "Music folder:": "Carpeta de música:",
    "File names:": "Nombres de archivo:",
    "Artist - Song": "Artista - Canción",
    "Song": "Canción",
    "Pause between downloads:": "Pausa entre descargas:",
    "  to  ": "  a  ",
    "  seconds": "  segundos",
    "Add pasted links to the links file": "Agregar los enlaces pegados al archivo de enlaces",
    "Trimming silence": "Recorte de silencio",
    "Silence is below:": "Silencio por debajo de:",
    "  dBFS   (lower = only real silence counts)": "  dBFS   (más bajo = solo cuenta el silencio real)",
    "Silence to keep:": "Silencio a conservar:",
    "  s before   ": "  s antes   ",
    "  s after the sound": "  s después del sonido",
    "Lyrics": "Letras",
    "Replace lyrics that are already there": "Reemplazar las letras que ya existen",
    "Maintenance": "Mantenimiento",
    "   installed: {version}": "   versión instalada: {version}",
    "Restore defaults": "Restaurar valores predeterminados",
    "Save": "Guardar",
    'Music folder: a simple folder name, without \\ / : * ? " < > | and not "machinery".':
        'Carpeta de música: un nombre de carpeta simple, sin \\ / : * ? " < > | y que no sea "machinery".',
    "Pause: 0 to 60 seconds, and the first number can't be bigger.":
        "Pausa: de 0 a 60 segundos, y el primer número no puede ser mayor.",
    "Silence threshold: between -90 and -10 dBFS.": "Umbral de silencio: entre -90 y -10 dBFS.",
    "Silence to keep: 0-5 s before, 0-10 s after.": "Silencio a conservar: 0-5 s antes, 0-10 s después.",
    "Please enter numbers only.": "Escribe solo números.",
    # settings.json (values checked by the rules in settings.py)
    '"{key}" must be a file path.': '"{key}" debe ser la ruta de un archivo.',
    '"{key}" must be true or false.': '"{key}" debe ser true o false.',
    '"{key}" must be one of: {choices}.': '"{key}" debe ser uno de: {choices}.',
    "settings.json can't be read (damaged?); the default settings are used.":
        "No se puede leer settings.json (¿está dañado?); se usan los ajustes predeterminados.",
    "settings.json: {problem} The default value is used instead.":
        "settings.json: {problem} Se usa el valor predeterminado.",
    'New songs will go to "{new}". Songs already in "{old}" stay there (they won\'t be downloaded '
    "again); move them yourself if you want them together.":
        'Las canciones nuevas irán a "{new}". Las que ya están en "{old}" se quedan ahí (no se '
        "volverán a descargar); muévelas tú si las quieres juntas.",
    "Options saved.": "Opciones guardadas.",

    # --- status line (end of every task) -----------------------------------
    "Complete!": "¡Completado!",
    "Complete: {problems} ({see})": "Completado: {problems} ({see})",
    "Cancelled. Run it again to continue where it stopped.":
        "Cancelado. Vuelve a ejecutarlo para continuar donde se quedó.",
    "see log": "ver registro",
    "see above": "ver arriba",
    "{n} link failed": "{n} enlace falló",
    "{n} links failed": "{n} enlaces fallaron",
    "{n} error": "{n} error",
    "{n} errors": "{n} errores",
    "{n} silent file": "{n} archivo sin sonido",
    "{n} silent files": "{n} archivos sin sonido",
    "{n} without lyrics": "{n} sin letra",
    "{n} warning": "{n} advertencia",
    "{n} warnings": "{n} advertencias",

    # --- downloading ------------------------------------------------------
    "yt-dlp {version} · {n} link · saving to {folder}\\": "yt-dlp {version} · {n} enlace · guardando en {folder}\\",
    "yt-dlp {version} · {n} links · saving to {folder}\\": "yt-dlp {version} · {n} enlaces · guardando en {folder}\\",
    "Downloading · link {i} of {n}": "Descargando · enlace {i} de {n}",
    " · song {j} of {m}": " · canción {j} de {m}",
    "song": "canción",
    "PLAYLIST": "LISTA",
    "Already in the music folder: {name} (skipped)": "Ya está en la carpeta de música: {name} (se omite)",
    "Waiting {s:.0f} s (avoids YouTube blocking)": "Esperando {s:.0f} s (evita bloqueos de YouTube)",
    "waiting {s:.0f} s": "esperando {s:.0f} s",
    "converting to MP3": "convirtiendo a MP3",
    "Saved: {name}": "Guardado: {name}",
    "done": "listo",
    "WARNING: ": "ADVERTENCIA: ",
    "Failed: {url}": "Falló: {url}",
    "Nothing new (already downloaded).": "Nada nuevo (ya estaba descargado).",
    "Downloading · done": "Descargando · terminado",

    # --- trimming ---------------------------------------------------------
    "Trimming silence: {n} file, threshold {threshold} dBFS, keeping {before} s before / {after} s "
    "after the sound":
        "Recortando silencio: {n} archivo, umbral {threshold} dBFS, conservando {before} s antes / "
        "{after} s después del sonido",
    "Trimming silence: {n} files, threshold {threshold} dBFS, keeping {before} s before / {after} s "
    "after the sound":
        "Recortando silencio: {n} archivos, umbral {threshold} dBFS, conservando {before} s antes / "
        "{after} s después del sonido",
    " (DRY RUN)": " (SIMULACIÓN)",
    "Trimming silence · file {i} of {n}": "Recortando silencio · archivo {i} de {n}",
    "{name}: no sound above {threshold} dBFS, skipped (broken download?)":
        "{name}: sin sonido por encima de {threshold} dBFS, se omite (¿descarga dañada?)",
    "{name}: nothing to trim": "{name}: nada que recortar",
    "-{start:.2f}s start, -{end:.2f}s end ({old:.1f}s -> {new:.1f}s)":
        "-{start:.2f}s al inicio, -{end:.2f}s al final ({old:.1f}s -> {new:.1f}s)",
    "{name}: would trim {what}": "{name}: se recortaría {what}",
    "{name}: trimmed {what}": "{name}: recortado {what}",
    "{name}: ERROR {error}": "{name}: ERROR {error}",
    "Trimming done: {trimmed} trimmed, {untouched} had no silence, {already} already done, "
    "{silent} silent, {errors} errors":
        "Recorte terminado: recortados {trimmed}, sin silencio que quitar {untouched}, "
        "ya hechos {already}, sin sonido {silent}, errores {errors}",
    "Trimming silence · done": "Recortando silencio · terminado",

    # --- lyrics -----------------------------------------------------------
    "Lyrics: checking {n} file on LRCLIB": "Letras: revisando {n} archivo en LRCLIB",
    "Lyrics: checking {n} files on LRCLIB": "Letras: revisando {n} archivos en LRCLIB",
    "Adding lyrics · file {i} of {n}": "Agregando letras · archivo {i} de {n}",
    "{name}: no artist/title, skipped": "{name}: sin artista/título, se omite",
    "{name}: ERROR contacting LRCLIB ({error}); will retry next run":
        "{name}: ERROR al contactar LRCLIB ({error}); se reintentará la próxima vez",
    "{name}: lyrics not found (looked up: {artist} - {title})":
        "{name}: letra no encontrada (se buscó: {artist} - {title})",
    "(looked up: {artist} - {title})": "(se buscó: {artist} - {title})",
    "{artist} - {title} (search)": "{artist} - {title} (búsqueda)",
    "{name}: instrumental (match: {match})": "{name}: instrumental (coincidencia: {match})",
    "{name}: lyrics added, {n} line (match: {match})": "{name}: letra agregada, {n} línea (coincidencia: {match})",
    "{name}: lyrics added, {n} lines (match: {match})": "{name}: letra agregada, {n} líneas (coincidencia: {match})",
    "{name}: would add, {n} line (match: {match})": "{name}: se agregaría, {n} línea (coincidencia: {match})",
    "{name}: would add, {n} lines (match: {match})": "{name}: se agregaría, {n} líneas (coincidencia: {match})",
    "Lyrics done: {added} added, {instrumental} instrumental, {already} already had lyrics, "
    "{not_found} not found, {errors} errors":
        "Letras terminadas: agregadas {added}, instrumentales {instrumental}, ya tenían letra {already}, "
        "no encontradas {not_found}, errores {errors}",
    "Adding lyrics · done": "Agregando letras · terminado",

    # --- updating yt-dlp --------------------------------------------------
    "Running: {command}": "Ejecutando: {command}",
    "Updating yt-dlp": "Actualizando yt-dlp",
    "yt-dlp updated. Close and reopen the app to use the new version.":
        "yt-dlp actualizado. Cierra y vuelve a abrir la app para usar la nueva versión.",
    "Update failed (see above).": "La actualización falló (ver arriba).",
    "Updating yt-dlp · done": "Actualizando yt-dlp · terminado",

    # --- requirements (Help, missing-package message, PROBLEM lines) ---------
    "downloads from YouTube (also installs yt-dlp-ejs and mutagen)":
        "descarga de YouTube (también instala yt-dlp-ejs y mutagen)",
    "solves YouTube's JavaScript challenges together with Deno":
        "resuelve los retos de JavaScript de YouTube junto con Deno",
    "reads and writes MP3 tags (names, lyrics)": "lee y escribe las etiquetas de los MP3 (nombres, letras)",
    "measures loudness to find the silence": "mide el volumen para encontrar el silencio",
    "the Windows 11 look of the window": "el aspecto de Windows 11 de la ventana",
    "converts to MP3, cuts the silence": "convierte a MP3, recorta el silencio",
    "JavaScript runtime yt-dlp needs for YouTube (2.3.0+)":
        "entorno de JavaScript que yt-dlp necesita para YouTube (2.3.0+)",
    "{name} not found ({purpose}). Install with:  {install}  then close and reopen the app.":
        "No se encontró {name} ({purpose}). Instálalo con:  {install}  y luego cierra y vuelve a abrir la app.",
    "Deno {version} is too old (needs 2.3.0+). Update with:  winget upgrade --id DenoLand.Deno -e":
        "Deno {version} es demasiado antiguo (se necesita 2.3.0+). Actualízalo con:  "
        "winget upgrade --id DenoLand.Deno -e",

    # --- command line (python -m machinery ...) ---------------------------
    "Download songs from YouTube as MP3s, trim the silence, even the volume and add lyrics.":
        "Descarga canciones de YouTube como MP3, recorta el silencio, iguala el volumen y agrega la letra.",
    'download every link in the links file (the "Download list" button)':
        'descarga todos los enlaces del archivo de enlaces (el botón "Descargar lista")',
    "Downloads every link in the links file into the music folder.":
        "Descarga todos los enlaces del archivo de enlaces en la carpeta de música.",
    'trim the silence of the songs (the "Trim silence" button)':
        'recorta el silencio de las canciones (el botón "Recortar silencio")',
    'add lyrics to the songs (the "Add lyrics" button)':
        'agrega la letra a las canciones (el botón "Agregar letras")',
    "fix wrong song names listed in machinery\\corrections.py":
        "corrige los nombres equivocados anotados en machinery\\corrections.py",
    "Renames songs and corrects their artist and title, as listed in NAME_FIXES in "
    "machinery\\corrections.py. Shows the plan first and changes nothing until you confirm.":
        "Cambia el nombre de las canciones y corrige su artista y título, según NAME_FIXES en "
        "machinery\\corrections.py. Primero muestra el plan y no cambia nada hasta que confirmes.",
    "Missing Python packages. Install them with:\n    {command}":
        "Faltan paquetes de Python. Instálalos con:\n    {command}",
    "Can't find the links file: {path}": "No se encuentra el archivo de enlaces: {path}",
    "{n} link in {path}": "{n} enlace en {path}",
    "{n} links in {path}": "{n} enlaces en {path}",
    "Trim silence at the start and end of MP3 files.": "Recorta el silencio al inicio y al final de archivos MP3.",
    "folder (subfolders included) or one .mp3": "carpeta (con sus subcarpetas) o un .mp3",
    "write trimmed copies here instead of in place":
        "guardar aquí copias recortadas en lugar de cambiar los originales",
    "silence level, dBFS": "nivel del silencio, en dBFS",
    "seconds of silence to keep before the sound": "segundos de silencio a conservar antes del sonido",
    "seconds of silence to keep after the sound": "segundos de silencio a conservar después del sonido",
    "also re-trim files already marked as trimmed":
        "volver a recortar también los archivos ya marcados como recortados",
    "only report, write nothing": "solo informar, sin escribir nada",
    "Add plain lyrics to MP3 files (LRCLIB).": "Agrega letras en texto plano a archivos MP3 (LRCLIB).",
    "folder or one .mp3": "carpeta o un .mp3",
    "replace lyrics that are already there": "reemplazar las letras que ya existen",
    "only look up and report": "solo buscar e informar",
    # fix-names
    "fix": "corregir",
    "already fixed": "ya corregido",
    "CONFLICT: both names exist, skipping": "CONFLICTO: existen los dos nombres, se omite",
    "not found": "no encontrado",
    "(artist: {artist} | title: {title})": "(artista: {artist} | título: {title})",
    "Nothing to do.": "Nada que hacer.",
    "Apply {n} change? [y/N] ": "¿Aplicar {n} cambio? [s/N] ",
    "Apply {n} changes? [y/N] ": "¿Aplicar {n} cambios? [s/N] ",
    "Cancelled, nothing changed.": "Cancelado, no se cambió nada.",
    "Done: {fixed} fixed, {errors} errors.": "Terminado: corregidos {fixed}, errores {errors}.",

    # --- search, playlist order, covers ----------------------------------
    "search": "búsqueda",
    'Empty search: write the song after the "?", e.g.  ? Artist - Song':
        'Búsqueda vacía: escribe la canción después del "?", p. ej.  ? Artista - Canción',
    'Nothing found on YouTube for "{words}".': 'No se encontró nada en YouTube para "{words}".',
    'Picked: "{title}" ({channel}), {reason}: {url}': 'Elegido: "{title}" ({channel}), {reason}: {url}',
    "official audio from the artist's Topic channel": 'audio oficial del canal "Tema" del artista',
    "its title says audio or lyrics": "su título dice audio o letra",
    "best remaining match": "el mejor de los demás resultados",
    "Playlist order saved: {name}": "Orden de la lista guardado: {name}",
    "Couldn't make the cover square: {error}": "No se pudo hacer cuadrada la portada: {error}",

    # --- even volume -------------------------------------------------------
    "Evening the volume of {n} file to {target} LUFS": "Igualando el volumen de {n} archivo a {target} LUFS",
    "Evening the volume of {n} files to {target} LUFS": "Igualando el volumen de {n} archivos a {target} LUFS",
    "Undoing the volume change of {n} file": "Deshaciendo el cambio de volumen de {n} archivo",
    "Undoing the volume change of {n} files": "Deshaciendo el cambio de volumen de {n} archivos",
    "Evening volume · file {i} of {n}": "Igualando volumen · archivo {i} de {n}",
    "Evening volume · done": "Igualando volumen · terminado",
    "Volume done: {changed} changed, {ok} were right already, {already} already done, "
    "{skipped} too quiet, {errors} errors":
        "Volumen terminado: {changed} cambiados, {ok} ya estaban bien, {already} ya hechos, "
        "{skipped} demasiado bajos, {errors} errores",
    "{change:+.1f} dB ({before:.1f} -> {after:.1f} LUFS)": "{change:+.1f} dB ({before:.1f} -> {after:.1f} LUFS)",
    ", limited so it doesn't distort": ", limitado para que no se distorsione",
    "{name}: {what}": "{name}: {what}",
    "{name}: would change {what}": "{name}: cambiaría {what}",
    "{name}: already at the right volume ({loudness:.1f} LUFS)":
        "{name}: ya tiene el volumen correcto ({loudness:.1f} LUFS)",
    "{name}: too quiet to measure, left as it is (broken download?)":
        "{name}: demasiado bajo para medirlo, se deja igual (¿descarga dañada?)",
    "{name}: volume back to the original ({change:+.1f} dB)": "{name}: volumen original de nuevo ({change:+.1f} dB)",
    "Volume": "Volumen",
    'Even the volume in "Do everything" and for pasted links':
        'Igualar el volumen en "Hacer todo" y en los enlaces pegados',
    "Target volume:": "Volumen objetivo:",
    "  LUFS   (YouTube and Spotify: about -14; lower = quieter)":
        "  LUFS   (YouTube y Spotify: cerca de -14; más bajo = más suave)",
    "Target volume: between -30 and -6 LUFS.": "Volumen objetivo: entre -30 y -6 LUFS.",
    "Square covers (keep the centre of the video picture)":
        "Portadas cuadradas (conserva el centro de la imagen del video)",

    # --- check library -----------------------------------------------------
    "Checking {n} song in {folder}\\": "Revisando {n} canción en {folder}\\",
    "Checking {n} songs in {folder}\\": "Revisando {n} canciones en {folder}\\",
    "Checking library · song {i} of {n}": "Revisando biblioteca · canción {i} de {n}",
    "Checking library · done": "Revisando biblioteca · terminado",
    "{n} song is also in a playlist folder:": "{n} canción también está en la carpeta de una lista:",
    "{n} songs are also in a playlist folder:": "{n} canciones también están en la carpeta de una lista:",
    "{n} song without lyrics:": "{n} canción sin letra:",
    "{n} songs without lyrics:": "{n} canciones sin letra:",
    "{n} song not trimmed yet:": "{n} canción sin recortar todavía:",
    "{n} songs not trimmed yet:": "{n} canciones sin recortar todavía:",
    "{n} song with its volume not evened yet:": "{n} canción sin el volumen igualado todavía:",
    "{n} songs with their volume not evened yet:": "{n} canciones sin el volumen igualado todavía:",
    "{n} song without a cover:": "{n} canción sin portada:",
    "{n} songs without a cover:": "{n} canciones sin portada:",
    "{n} song with a cover that isn't square:": "{n} canción con una portada que no es cuadrada:",
    "{n} songs with a cover that isn't square:": "{n} canciones con una portada que no es cuadrada:",
    "{n} song that can't be read:": "{n} canción que no se puede leer:",
    "{n} songs that can't be read:": "{n} canciones que no se pueden leer:",
    "Everything looks good.": "Todo se ve bien.",
    "Couldn't move the copies to the Recycle Bin: {error}":
        "No se pudieron mover las copias a la Papelera de reciclaje: {error}",
    "To the Recycle Bin: {name}": "A la Papelera de reciclaje: {name}",
    "Removing copies · done": "Quitando copias · terminado",
    "Making {n} cover square": "Haciendo cuadrada {n} portada",
    "Making {n} covers square": "Haciendo cuadradas {n} portadas",
    "Square covers · song {i} of {n}": "Portadas cuadradas · canción {i} de {n}",
    "Square covers · done": "Portadas cuadradas · terminado",
    "{name}: cover made square": "{name}: portada cuadrada",
    "{app} · Check library": "{app} · Revisar biblioteca",
    "All {n} songs look good.": "Las {n} canciones se ven bien.",
    "{n} song checked. What needs attention:": "{n} canción revisada. Lo que necesita atención:",
    "{n} songs checked. What needs attention:": "{n} canciones revisadas. Lo que necesita atención:",
    "Nothing to do: every song is trimmed, evened and has lyrics and a square cover, "
    "and there are no extra copies.":
        "Nada que hacer: todas las canciones están recortadas, con el volumen igualado, con letra y "
        "portada cuadrada, y no hay copias de más.",
    "{n} song is also in a playlist folder": "{n} canción también está en la carpeta de una lista",
    "{n} songs are also in a playlist folder": "{n} canciones también están en la carpeta de una lista",
    "{n} song with a cover that isn't square": "{n} canción con una portada que no es cuadrada",
    "{n} songs with a cover that isn't square": "{n} canciones con una portada que no es cuadrada",
    "{n} song not trimmed yet": "{n} canción sin recortar todavía",
    "{n} songs not trimmed yet": "{n} canciones sin recortar todavía",
    "{n} song with its volume not evened yet": "{n} canción sin el volumen igualado todavía",
    "{n} songs with their volume not evened yet": "{n} canciones sin el volumen igualado todavía",
    "{n} song without lyrics": "{n} canción sin letra",
    "{n} songs without lyrics": "{n} canciones sin letra",
    "{n} song without a cover": "{n} canción sin portada",
    "{n} songs without a cover": "{n} canciones sin portada",
    "{n} song that can't be read": "{n} canción que no se puede leer",
    "{n} songs that can't be read": "{n} canciones que no se pueden leer",
    "The same video is in the main folder and in a playlist folder. The playlist copy keeps the "
    'playlist complete, so the main-folder copy can go: "Send … to the Recycle Bin" '
    "(you can restore it from there).":
        "El mismo video está en la carpeta principal y en la carpeta de una lista. La copia de la lista "
        'la mantiene completa, así que la copia de la carpeta principal puede irse: "Enviar … a la '
        'Papelera de reciclaje" (puedes recuperarla desde ahí).',
    '"Make … square" keeps the centre of the picture. The sound is not touched.':
        '"Hacer … cuadrada(s)" conserva el centro de la imagen. El sonido no se toca.',
    'Press "Trim silence".': 'Presiona "Recortar silencio".',
    'Press "Even volume".': 'Presiona "Igualar volumen".',
    'Press "Add lyrics". Songs the lyrics database doesn\'t know stay without them.':
        'Presiona "Agregar letras". Las canciones que la base de datos de letras no conoce se quedan sin ella.',
    "The video had no picture, or the song wasn't downloaded with this app.":
        "El video no tenía imagen, o la canción no se descargó con esta app.",
    "The file may be damaged: download it again.": "El archivo puede estar dañado: descárgalo de nuevo.",
    "Send {n} copy to the Recycle Bin": "Enviar {n} copia a la Papelera de reciclaje",
    "Send {n} copies to the Recycle Bin": "Enviar {n} copias a la Papelera de reciclaje",
    "Make {n} cover square": "Hacer cuadrada {n} portada",
    "Make {n} covers square": "Hacer cuadradas {n} portadas",
    "Send {n} main-folder copy to the Recycle Bin?\n\nIts playlist copy stays. "
    "You can restore it from the Recycle Bin.":
        "¿Enviar {n} copia de la carpeta principal a la Papelera de reciclaje?\n\nSu copia de la lista "
        "se queda. Puedes recuperarla desde la Papelera de reciclaje.",
    "Send {n} main-folder copies to the Recycle Bin?\n\nTheir playlist copies stay. "
    "You can restore them from the Recycle Bin.":
        "¿Enviar {n} copias de la carpeta principal a la Papelera de reciclaje?\n\nSus copias de las "
        "listas se quedan. Puedes recuperarlas desde la Papelera de reciclaje.",

    # --- command line (newer commands) -------------------------------------
    "only the links that failed last time (machinery\\data\\failed.txt)":
        "solo los enlaces que fallaron la última vez (machinery\\data\\failed.txt)",
    "{n} link failed last time": "{n} enlace falló la última vez",
    "{n} links failed last time": "{n} enlaces fallaron la última vez",
    'make every song about equally loud (the "Even volume" button)':
        'deja todas las canciones con un volumen parecido (el botón "Igualar volumen")',
    "Make every song about equally loud, without re-encoding.":
        "Deja todas las canciones con un volumen parecido, sin volver a codificarlas.",
    "target loudness, LUFS": "volumen objetivo, LUFS",
    "put the songs back to their original volume": "regresa las canciones a su volumen original",
    'report what needs doing in the music folder (the "Check library" button)':
        'informa qué falta en la carpeta de música (el botón "Revisar biblioteca")',
    "Report copies, missing lyrics, untrimmed songs, uneven volume and missing or non-square covers.":
        "Informa copias, letras faltantes, canciones sin recortar, volumen sin igualar y portadas "
        "faltantes o no cuadradas.",
    "send main-folder copies of songs that are also in a playlist folder to the Recycle Bin":
        "envía a la Papelera de reciclaje las copias de la carpeta principal de canciones que también "
        "están en la carpeta de una lista",
    "make the covers that aren't square square": "hace cuadradas las portadas que no lo son",

    # --- interface and comfort ---------------------------------------------
    "Update now": "Actualizar ahora",
    "yt-dlp is {days} days old. Old versions cause most download failures.":
        "yt-dlp tiene {days} días de antigüedad. Las versiones viejas causan la mayoría de las descargas fallidas.",
    "yt-dlp was updated. Close and reopen the app to use the new version.":
        "yt-dlp se actualizó. Cierra y vuelve a abrir la app para usar la versión nueva.",
    "yt-dlp {version} is {days} days old: update it (button at the top).":
        "yt-dlp {version} tiene {days} días de antigüedad: actualízalo (botón de arriba).",
    "Edit links": "Editar enlaces",
    "Cut": "Cortar",
    "Copy": "Copiar",
    "Paste": "Pegar",
    "Select all": "Seleccionar todo",
    '"{key}" must be a window size and position like "820x700+100+50".':
        '"{key}" debe ser un tamaño y una posición de ventana como "820x700+100+50".',

    # --- installed version: parts downloaded at first start ---------------------
    "Some parts the app needs are missing:\n\n{names}\n\nDownload them now from the internet? (about a minute)":
        "Faltan algunas partes que la app necesita:\n\n{names}\n\n¿Descargarlas ahora de internet? (cerca de un minuto)",
    "Downloading the parts the app needs…": "Descargando las partes que la app necesita…",
    "The download didn't work. Check the internet connection and open the app again.":
        "La descarga no funcionó. Revisa la conexión a internet y vuelve a abrir la app.",

    # --- no internet (network.py) ---
    "No internet connection (can't reach {site}).": "No hay conexión a internet (no se puede llegar a {site}).",
    "No internet connection.\n\nThe app needs the internet to download songs, lyrics and updates, "
    "and it can't reach {site} right now.\n\nCheck that the computer is connected (Wi-Fi or cable) "
    "and try again.":
        "No hay conexión a internet.\n\nLa app necesita internet para descargar canciones, letras y "
        "actualizaciones, y ahora no puede llegar a {site}.\n\nRevisa que la computadora esté "
        "conectada (Wi-Fi o cable) e inténtalo de nuevo.",
    "The internet connection was lost during the task. When it's back, run the task again: "
    "it continues where it stopped.":
        "Se perdió la conexión a internet durante la tarea. Cuando vuelva, ejecuta la tarea otra "
        "vez: sigue donde se quedó.",
    "internet connection lost": "se perdió la conexión a internet",
    "No internet connection: can't reach {site}. Check the connection and try again.":
        "No hay conexión a internet: no se puede llegar a {site}. Revisa la conexión e inténtalo de nuevo.",
}
