"""Build the companion characters with the same three animated rigs.

Run with Python from the package root. Blender 4.3 must be on PATH.
    python Source/cast.py
    python Source/cast.py --characters KaoPan --forms Mini Full
"""
from pathlib import Path
import argparse
import os
import subprocess

# Identity color, socket shade, material label and custom model components.
CHARACTERS = {
    'KaoOk':  ('FA9285', 'DB786E', 'Coral', 'cast_care.py'),
    'KaoPan': ('FF9B15', 'E3840D', 'Orange', 'cast_pan.py'),
    'KaoPro': ('203F6A', '173255', 'Navy', 'cast_care.py'),
}
FORMS = ('Basic', 'Mini', 'Full')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--characters', nargs='+', choices=CHARACTERS, default=CHARACTERS)
    parser.add_argument('--forms', nargs='+', choices=FORMS, default=FORMS)
    args = parser.parse_args()
    model = Path(__file__).with_name('model.py').resolve()
    for character in args.characters:
        for form in args.forms:
            print(f'Building {character} / {form}', flush=True)
            env = dict(os.environ, FORM=form, CAST=character, BUILD='ALL')
            subprocess.run(['blender', '-b', '-t', '1', '--factory-startup',
                            '--python-exit-code', '1', '-P', str(model)], env=env, check=True)


if __name__ == '__main__':
    main()
