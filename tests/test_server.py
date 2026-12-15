import json
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import urlopen

SCRIPT = Path(__file__).resolve().parents[1] / 'repomap.py'


class LocalServerTests(unittest.TestCase):
    def test_scanning_and_preview_protection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'hello.py').write_text('print("hello")\n', encoding='utf-8')
            proc = subprocess.Popen(
                [sys.executable, '-u', str(SCRIPT), '--no-browser', str(root)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )
            try:
                url = proc.stdout.readline().strip().split('RepoMap: ')[-1]
                self.assertTrue(url.startswith('http://127.0.0.1:'), url)
                with urlopen(url + '/api/scan', timeout=4) as response:
                    data = json.load(response)
                self.assertIn('hello.py', [n['id'] for n in data['nodes']])
                with self.assertRaises(HTTPError) as context:
                    urlopen(url + '/api/preview?file=hello.py', timeout=4)
                self.assertEqual(context.exception.code, 403)
                with urlopen(url, timeout=4) as response:
                    html = response.read().decode('utf-8')
                token = re.search(r'token=([A-Za-z0-9_\-]+)', html)
                self.assertIsNotNone(token)
                with urlopen(url + '/api/preview?file=hello.py&token=' + token.group(1), timeout=4) as response:
                    preview = json.load(response)
                self.assertIn('hello', preview['text'])
                with self.assertRaises(HTTPError) as outside:
                    urlopen(url + '/api/preview?file=../secret.txt&token=' + token.group(1), timeout=4)
                self.assertEqual(outside.exception.code, 403)
            finally:
                proc.terminate()
                try:
                    proc.communicate(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.communicate()


if __name__ == '__main__':
    unittest.main()
