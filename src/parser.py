"""Разбор учебного конфигурационного языка."""
from pathlib import Path

from lark import Lark, Transformer


GRAMMAR_PATH = Path(__file__).with_name('grammar.lark')

class ConfigTransformer(Transformer):
    """Преобразовать разобранный текст в значения Python. 1-3"""

    def __init__(self):
        super().__init__()
        self.constants = {}

    def number(self, items):
        """Преобразовать число в int. 2"""
        return int(items[0])

    def dictionary(self, items):
        """Создать словарь из пар ключ-значение. 2"""
        result = {}
        for name, value in items:
            if name in result:
                raise ValueError(f'Повторяющийся ключ: {name}')
            result[name] = value
        return result

    def pair(self, items):
        """Вернуть имя и значение поля. 2"""
        return str(items[0]), items[1]

    def declaration(self, items):
        """Сохранить объявленную константу. 3"""
        name, value = str(items[0]), items[1]
        if name in self.constants:
            raise ValueError(f'Константа уже определена: {name}')
        self.constants[name] = value
        return None

    def reference(self, items):
        """Подставить значение константы. 3"""
        name = str(items[0])[1:-1]
        if name not in self.constants:
            raise ValueError(f'Неизвестная константа: {name}')
        return self.constants[name]

    def start(self, items):
        """Получить итоговое значение. 1-3"""
        return items[-1]

def parse_config(text):
    """Разобрать конфигурацию через Lark. 1-3"""
    grammar = GRAMMAR_PATH.read_text(encoding='utf-8')
    tree = Lark(grammar, parser='lalr').parse(text)
    return ConfigTransformer().transform(tree)
