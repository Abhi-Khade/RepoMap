import tempfile
import unittest
from pathlib import Path

from universal import scan


class ScannerTests(unittest.TestCase):
    def test_python_and_javascript_imports(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'src').mkdir()
            (root / 'src' / 'main.js').write_text("import './utils.js';\n", encoding='utf-8')
            (root / 'src' / 'utils.js').write_text('export const value = 42;\n', encoding='utf-8')
            (root / 'app.py').write_text('import helpers\n', encoding='utf-8')
            (root / 'helpers.py').write_text('def greet(): return 1\n', encoding='utf-8')
            result = scan(root)
            connections = {(e['source'], e['target']) for e in result['edges']}
            self.assertIn(('src/main.js', 'src/utils.js'), connections)
            self.assertIn(('app.py', 'helpers.py'), connections)
            self.assertFalse(result['errors'])

    def test_generated_directories_are_skipped(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'build').mkdir()
            (root / 'build' / 'output.py').write_text('print(1)')
            (root / 'src.py').write_text('print(2)')
            result = scan(root)
            self.assertEqual([n['id'] for n in result['nodes']], ['src.py'])

    def test_images_are_indexed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'test.png').write_bytes(b'not a real image')
            result = scan(root)
            self.assertEqual(result['nodes'][0]['language'], 'Image')


if __name__ == '__main__':
    unittest.main()
