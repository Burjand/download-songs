r"""
corrections.py - hand-maintained fixes for what the automatic rules get wrong.

Edit this file with any text editor (Notepad is fine). Keep the quotes,
colons, commas and brackets exactly as in the examples.
"""

# ----------------------------------------------------------------------------
# Wrong song names, applied with:   python -m machinery fix-names
# ----------------------------------------------------------------------------
# current file name  ->  (new file name, artist tag, title tag)
# File names can't contain  \ / : * ? " < > |  on Windows; tags can.
# Copy the current name from File Explorer (F2, Ctrl+C): it must match exactly.
# Example (remove the # at the start of both lines to use it):
#   "Song Title - Artist Name.mp3":
#       ("Artist Name - Song Title.mp3", "Artist Name", "Song Title"),
NAME_FIXES = {
}

# ----------------------------------------------------------------------------
# Songs whose lyrics must be looked up under ANOTHER artist/title, e.g. covers
# whose performer isn't in the lyrics database. Used by "Add lyrics".
# ----------------------------------------------------------------------------
# "file name.mp3": ("artist to look up", "title to look up"),
# Example (remove the # at the start of both lines to use it):
#   "Cover Band - Song Title (Metal Cover).mp3":
#       ("Original Artist", "Song Title"),
LYRICS_LOOKUP_AS = {
}
