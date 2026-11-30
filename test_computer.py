import tempfile, unittest
from pathlib import Path
import computer

class ComputerSafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        computer.WORKSPACE_DIR=self.tmp.name
    def tearDown(self): self.tmp.cleanup()
    def test_parent_traversal_is_rejected(self):
        with self.assertRaises(ValueError): computer._inside_workspace('../outside.txt')
    def test_note_creation_never_overwrites(self):
        computer.create_note('sample.txt','first')
        with self.assertRaises(FileExistsError): computer.create_note('sample.txt','second')
    def test_search_and_read(self):
        Path(self.tmp.name,'invoice.txt').write_text('JARVIS test',encoding='utf-8')
        self.assertEqual(computer.read_workspace_file('invoice.txt'),'JARVIS test')
        self.assertEqual(len(computer.search_workspace('invoice')),1)
    def test_website_requires_http_scheme(self):
        self.assertIn('complete http',computer.open_website('javascript:alert(1)'))

if __name__=='__main__': unittest.main()
