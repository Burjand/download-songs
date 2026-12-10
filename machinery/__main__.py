"""Makes  python -m machinery <command>  work (see cli/__init__.py)."""

from .cli import main

raise SystemExit(main())
