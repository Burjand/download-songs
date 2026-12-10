"""
gui - the window (Tkinter, with the Windows 11 "Sun Valley" theme if installed).

    startup.py         what happens when "songs download.pyw" is opened
    app.py             the main window
    runner.py          runs a task in the background and reports back to the window
    help_window.py     the ? window
    help_texts.py      its text, in English and Spanish
    options_window.py  the ⚙ Options window
    library_window.py  the "Check library" report
    theme.py           light/dark colours, fonts, optional Windows 11 look
    notify.py          taskbar flash and sound when a long task ends
    placement.py       the window reopens where it was
    helpers.py         small utilities: open a folder or Notepad, right-click
                       menus, the text box with a grey hint
"""

APP_NAME = "Songs download"  # English key; T(APP_NAME) is the name shown
