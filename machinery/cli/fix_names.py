r"""
python -m machinery fix-names  -  fix the song names listed in
NAME_FIXES in machinery\corrections.py.

Shows the plan first and changes nothing until you type  y  (or  s).
Fixes already applied are reported as "already fixed" and left alone, so
the list can keep growing over time. The work itself is in core/rename.py.
"""

from ..corrections import NAME_FIXES
from ..i18n import N, T
from .. import paths
from ..settings import music_dir


def add_parser(subparsers, settings: dict) -> None:
    p = subparsers.add_parser(
        "fix-names", help=T("fix wrong song names listed in machinery\\corrections.py"),
        description=T("Renames songs and corrects their artist and title, as listed in NAME_FIXES "
                      "in machinery\\corrections.py. Shows the plan first and changes nothing "
                      "until you confirm."))
    p.set_defaults(run=run)


def run(args, settings: dict) -> int:
    from mutagen import MutagenError

    from ..core.rename import FIX, apply_fix, plan_fixes
    root = music_dir(settings)
    print(f"\n{root.name}\\")
    plan = plan_fixes(NAME_FIXES, root)
    for fix in plan:
        place = "" if fix.folder == root else f"{fix.folder.relative_to(root)}\\"
        print(f"  [{T(fix.status)}]  {place}{fix.old}\n      -> {fix.new}   "
              + T("(artist: {artist} | title: {title})", artist=fix.artist, title=fix.title))
    to_apply = [fix for fix in plan if fix.status == FIX]
    if not to_apply:
        print("\n" + T("Nothing to do."))
        return 0
    answer = input("\n" + N(len(to_apply), "Apply {n} change? [y/N] ", "Apply {n} changes? [y/N] "))
    if answer.strip().lower() not in ("y", "s"):  # y = yes, s = sí
        print(T("Cancelled, nothing changed."))
        return 0

    errors = 0
    for fix in to_apply:
        try:
            apply_fix(fix)
            print(f"  OK  {fix.folder.relative_to(paths.ROOT)}\\{fix.new}")
        except (OSError, MutagenError) as e:
            errors += 1
            print(f"  ERROR  {fix.folder.relative_to(paths.ROOT)}\\{fix.old}: {e}")
    print("\n" + T("Done: {fixed} fixed, {errors} errors.", fixed=len(to_apply) - errors, errors=errors))
    return 1 if errors else 0
