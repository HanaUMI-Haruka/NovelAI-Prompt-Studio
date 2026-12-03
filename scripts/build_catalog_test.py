import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('catalog_builder', Path(__file__).with_name('build_catalog.py'))
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

class NoticeMergeTest(unittest.TestCase):
    url = 'https://github.com/example/catalog'
    notice = '标签快照\n\n来源：' + url + '\n固定提交：new\nMIT License\nSOFTWARE.\n'

    def test_preserves_other_notices_and_replaces_only_catalog_block(self):
        existing = '项目声明\n依赖署名\n\n来源：' + self.url + '\n固定提交：old\nMIT License\nSOFTWARE.\n\n作品媒介声明 ODbL-1.0\n'
        merged = builder.merge_catalog_notice(existing, self.notice, self.url)
        self.assertTrue(merged.startswith('项目声明\n依赖署名\n\n'))
        self.assertTrue(merged.endswith('\n\n作品媒介声明 ODbL-1.0\n'))
        self.assertIn('固定提交：new', merged)
        self.assertNotIn('固定提交：old', merged)

    def test_initial_import_uses_complete_catalog_notice(self):
        self.assertEqual(builder.merge_catalog_notice('', self.notice, self.url), self.notice)

    def test_unknown_existing_source_is_not_overwritten(self):
        with self.assertRaises(ValueError):
            builder.merge_catalog_notice('其他许可原文', self.notice, self.url)

    def test_incomplete_existing_license_is_not_overwritten(self):
        with self.assertRaises(ValueError):
            builder.merge_catalog_notice('来源：' + self.url + '\n不完整许可', self.notice, self.url)

if __name__ == '__main__':
    unittest.main()
