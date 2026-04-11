#!/usr/bin/env python
"""
Django's command-line utility for administrative tasks.

WHAT THIS FILE DOES:
  This is the ENTRY POINT when you run commands like:
    python manage.py runserver   → start the development server
    python manage.py migrate     → apply database migrations
    python manage.py createsuperuser → create an admin user

CONCEPT - Shebang (line 1):
  #!/usr/bin/env python tells the operating system to run this file with Python.
  On Unix/Mac you can run: ./manage.py runserver (if executable).

CONCEPT - __name__ == '__main__':
  When you run "python manage.py runserver", Python executes this file.
  The code under "if __name__ == '__main__':" runs ONLY when the file is run
  directly (not when imported). So main() is called only when you execute manage.py.
"""
import os
import sys


def main():
    """
    Run administrative tasks.
    This function is called when you execute: python manage.py <command>
    """
    # Tell Django which settings file to use. Django looks for a module
    # named "libaaz.settings" (the file libaaz/settings.py). This must be
    # set before Django is imported.
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'libaaz.settings')

    try:
        # Import Django's function that runs commands (runserver, migrate, etc.)
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        # If Django is not installed, Python raises ImportError. We re-raise
        # with a clearer message so the user knows to install Django.
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    # Run the command you typed. e.g. sys.argv = ['manage.py', 'runserver']
    # execute_from_command_line() parses that and runs the right Django command.
    execute_from_command_line(sys.argv)


# This block runs only when you run: python manage.py ...
# (not when another file imports manage.py)
if __name__ == '__main__':
    main()
