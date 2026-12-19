"""Enlaza un banco con los objetos de una compilación Ninja de Endless Sky 0.11.4."""
import argparse
from pathlib import Path
import shlex
import subprocess
from tempfile import TemporaryDirectory


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('build', type=Path)
    p.add_argument('salida', type=Path)
    p.add_argument('--ninja', default='ninja')
    p.add_argument('--objetivo', default='EndlessSky')
    p.add_argument('--unidad', default='main.cpp')
    p.add_argument('--fuente', type=Path, default=Path(__file__).with_name('motor.cpp'))
    a = p.parse_args()
    filename = a.unidad+'.o'
    commands = subprocess.check_output([a.ninja, '-t', 'commands', a.objetivo], cwd=a.build, text=True)
    targets = [line for line in commands.splitlines() if '/'+filename in line]
    if len(targets) != 2:
        p.error(f'Se esperaban compilación y enlace de {filename}, se encontraron {len(targets)}')
    output = a.salida.resolve()
    with TemporaryDirectory() as scratch:
        obj = str(Path(scratch)/filename)
        for line in targets:
            params = shlex.split(line.strip().removeprefix(': && ').removesuffix(' && :'))
            compile_unit = '-c' in params
            converted = [obj if arg.endswith('/'+filename) else
                         obj+'.d' if arg.endswith('/'+filename+'.d') else
                         str(a.fuente.resolve()) if arg.endswith('/'+a.unidad) else arg
                         for arg in params if not arg.startswith('--dependency-file=')]
            if compile_unit:
                converted.insert(1, '-fno-access-control')
            else:
                converted[converted.index('-o')+1] = str(output)
            subprocess.run(converted, cwd=a.build, check=True)


if __name__ == '__main__':
    main()
