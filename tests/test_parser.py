"""Тесты транслятора конфигураций."""
import sys
import unittest
from pathlib import Path

from lark.exceptions import LarkError, VisitError

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / 'src')
)

from parser import parse_config

class ParserTests(unittest.TestCase):
    """Проверить синтаксис учебного языка. 1-3"""

    def test_number(self):
        """Проверить целое число. 2"""
        self.assertEqual(parse_config('123'), 123)

    def test_zero(self):
        """Проверить нулевое значение. 2"""
        self.assertEqual(parse_config('0'), 0)

    def test_dictionary(self):
        """Проверить простой словарь. 2"""
        result = parse_config('@{port = 8080;}')
        self.assertEqual(result, {'port': 8080})

    def test_empty_dictionary(self):
        """Проверить пустой словарь. 2"""
        self.assertEqual(parse_config('@{}'), {})

    def test_nested_dictionary(self):
        """Проверить вложенный словарь. 2"""
        source = '@{server = @{port = 8080;};}'
        result = parse_config(source)
        self.assertEqual(
            result,
            {'server': {'port': 8080}}
        )

    def test_deep_nesting(self):
        """Проверить несколько уровней вложенности. 2"""
        source = '@{a = @{b = @{c = 3;};};}'
        result = parse_config(source)
        self.assertEqual(
            result,
            {'a': {'b': {'c': 3}}}
        )

    def test_comment(self):
        """Проверить однострочный комментарий. 2"""
        source = '*> Комментарий\n@{port = 8080;}'
        self.assertEqual(
            parse_config(source),
            {'port': 8080}
        )

    def test_constant(self):
        """Проверить подстановку константы. 3"""
        source = 'set port = 8080\n@{value = $port$;}'
        self.assertEqual(
            parse_config(source),
            {'value': 8080}
        )

    def test_nested_constant(self):
        """Проверить константу внутри словаря. 3"""
        source = (
            'set port = 8080\n'
            '@{server = @{value = $port$;};}'
        )
        self.assertEqual(
            parse_config(source),
            {'server': {'value': 8080}}
        )

    def test_constant_reference(self):
        """Проверить константу через другую. 3"""
        source = (
            'set first = 12\n'
            'set second = $first$\n'
            '@{value = $second$;}'
        )
        self.assertEqual(
            parse_config(source),
            {'value': 12}
        )

    def test_invalid_syntax(self):
        """Проверить отсутствие точки с запятой. 2"""
        with self.assertRaises(LarkError):
            parse_config('@{port = 8080}')

    def test_invalid_name(self):
        """Проверить неверное имя ключа. 2"""
        with self.assertRaises(LarkError):
            parse_config('@{Port = 8080;}')

    def test_negative_number(self):
        """Проверить запрет отрицательных чисел. 2"""
        with self.assertRaises(LarkError):
            parse_config('@{value = -5;}')

    def test_unknown_constant(self):
        """Проверить неизвестную константу. 3"""
        with self.assertRaises(VisitError):
            parse_config('@{port = $missing$;}')

    def test_duplicate_key(self):
        """Проверить повторяющийся ключ. 2"""
        with self.assertRaises(VisitError):
            parse_config('@{port = 1; port = 2;}')

    def test_duplicate_constant(self):
        """Проверить повторное объявление. 3"""
        source = (
            'set port = 80\n'
            'set port = 90\n'
            '@{value = $port$;}'
        )
        with self.assertRaises(VisitError):
            parse_config(source)

if __name__ == '__main__':
    unittest.main()
