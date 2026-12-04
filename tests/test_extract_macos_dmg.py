import unittest

from scripts.extract_macos_dmg import select_entries


class MacosArchiveSelectionTests(unittest.TestCase):
    def test_distinct_archive_names_cannot_alias_the_same_output(self):
        name = 'Tool.app/Contents/Resources/icon.dat'
        row = {'Path': name, 'Folder': '-', 'Mode': '-rw-r--r--', 'Size': '4'}
        self.assertEqual(select_entries([row]), [row])
        for alias in ('Tool.app/Contents/Resources/./icon.dat',
                      'Tool.app/Contents/Resources//icon.dat', './' + name):
            with self.subTest(alias=alias):
                with self.assertRaisesRegex(ValueError, 'unsafe archive path'):
                    select_entries([row, {**row, 'Path': alias}])


if __name__ == '__main__':
    unittest.main()
