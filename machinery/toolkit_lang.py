r"""
toolkit_lang.py - the app's texts in English and Spanish.

Standard library only, like toolkit_settings.py.

How it works: the English text is the key. Every visible text in the app,
the engine and the scripts goes through T(), which returns it in the current
language:

    T("Saved: {name}", name="Queen - Bohemian Rhapsody.mp3")
        English  ->  Saved: Queen - Bohemian Rhapsody.mp3
        Spanish  ->  Guardada: Queen - Bohemian Rhapsody.mp3

N() picks the singular or plural form first ("1 error" / "3 errors").
A text missing from ES simply stays in English, so nothing ever breaks.
To change a Spanish text, edit it in ES below (keep the {names} as they are).
"""

import locale
import os

LANGUAGES = ("en", "es")
_current = "en"


def set_language(code: str) -> None:
    global _current
    _current = code if code in LANGUAGES else "en"


def language() -> str:
    return _current


def windows_language() -> str:
    """'es' if Windows is in Spanish (any country), otherwise 'en'."""
    if os.name == "nt":
        try:
            import ctypes
            lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()  # display language
            return "es" if lang_id & 0x3FF == 0x0A else "en"  # 0x0A = Spanish, all countries
        except Exception:
            pass
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):  # Linux / macOS
        if os.environ.get(var):
            return "es" if os.environ[var].lower().startswith("es") else "en"
    try:
        name = locale.getlocale()[0] or ""
    except ValueError:
        name = ""
    return "es" if name.lower().startswith(("es", "spanish")) else "en"


def T(text: str, **values) -> str:
    """text in the current language, with {placeholders} filled in."""
    if _current == "es":
        text = ES.get(text, text)
    return text.format(**values) if values else text


def N(count: int, singular: str, plural: str, **values) -> str:
    """Like T(), choosing the singular or the plural form. {n} is the count."""
    return T(singular if count == 1 else plural, n=count, **values)


# ----------------------------------------------------------------------------
# Spanish
# ----------------------------------------------------------------------------
ES = {
    # --- the window -------------------------------------------------------
    "Songs download": "Descarga de canciones",
    "⚙  Options": "⚙  Opciones",
    "Links file:": "Archivo de enlaces:",
    "  (default)": "  (predeterminado)",
    "Choose…": "Elegir…",
    "Default": "Predeterminado",
    "Paste a link:": "Pega un enlace:",
    "Download": "Descargar",
    "also trim and add lyrics": "también recortar y agregar letras",
    "Download list": "Descargar lista",
    "Trim silence": "Recortar silencio",
    "Add lyrics": "Agregar letras",
    "▶   Do everything   (download → trim → lyrics)": "▶   Hacer todo   (descargar → recortar → letras)",
    "Do everything": "Hacer todo",
    "Download link": "Descargar enlace",
    "Download link + trim + lyrics": "Descargar enlace + recortar + letras",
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
    "Ready · yt-dlp {version} · songs go to {folder}\\":
        "Listo · yt-dlp {version} · las canciones van a {folder}\\",
    "Deleted {n} log file older than {days} days.": "Se borró {n} registro de más de {days} días.",
    "Deleted {n} log files older than {days} days.": "Se borraron {n} registros de más de {days} días.",
    "The Windows 11 look needs sv-ttk:  {command}": "El aspecto de Windows 11 necesita sv-ttk:  {command}",
    "PROBLEM: ": "PROBLEMA: ",
    "# Paste one YouTube link per line (songs or playlists).\n# Lines starting with # are ignored.\n":
        "# Pega un enlace de YouTube por línea (canciones o listas de reproducción).\n"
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

    # --- command-line scripts ---------------------------------------------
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
    # fix_names.py
    "mutagen is missing. Install with:  {command}": "Falta mutagen. Instálalo con:  {command}",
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
}
