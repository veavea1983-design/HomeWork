"""Командный интерфейс транслятора конфигураций."""
import argparse
import sys
from pathlib import Path

import yaml
from lark.exceptions import LarkError, VisitError

from parser import parse_config

def parse_arguments(argv=None):
    """Получить путь к выходному YAML-файлу. 4"""
    parser = argparse.ArgumentParser(
        description='Транслятор учебного языка в YAML'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Путь к выходному YAML-файлу'
    )
    return parser.parse_args(argv)

def main(argv=None):
    """Прочитать ввод и записать результат в YAML. 4"""
    args = parse_arguments(argv)

    try:
        source = sys.stdin.read()
        result = parse_config(source)

        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)

        with output.open('w', encoding='utf-8') as file:
            yaml.safe_dump(
                result,
                file,
                allow_unicode=True,
                sort_keys=False
            )

    except VisitError as error:
        print(f'Ошибка: {error.orig_exc}', file=sys.stderr)
        return 1
    except (LarkError, ValueError, OSError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return 1

    print(f'YAML сохранён: {output}')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
