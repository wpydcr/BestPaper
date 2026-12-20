"""Regression checks for the shared instructions and platform entries."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = [ROOT / name for name in ('SKILL.md', 'SKILL.codex.md')]


def read(path):
    return path.read_text(encoding='utf-8')


class SharedRules(unittest.TestCase):
    def test_same_workflow(self):
        bodies = [read(p).split('\n---\n', 1)[1] for p in ENTRIES]
        self.assertEqual(*bodies)
        self.assertNotIn('hooks:', read(ENTRIES[1]))

    def test_optional_polishing_only(self):
        advice = '仅在作者启动最终润色后，建议使用 Opus 4.6，不作强制要求。'
        paths = ENTRIES + list((ROOT / 'references').rglob('*')) + list((ROOT / 'scripts').glob('*.py'))
        for p in paths:
            if not p.is_file() or p.suffix not in ('.md', '.json', '.py', '.yaml', '.yml'):
                continue
            with self.subTest(path=p):
                text = read(p)
                self.assertEqual(text.count(advice), int(p in ENTRIES))
                self.assertNotRegex(text.replace(advice, ''), r'(?i)\b(?:opus|fable|sonnet|haiku|gpt[-.\d]+|gemini)\b|最高价格|最高档|型号回执|实际返回型号|模型档次|模型身份未确认|(?m:^\s*model\s*:)')
                self.assertNotRegex(text, r'(?i)[a-z]:[/\\](?:users|home)[/\\]|/(?:home|Users)/[^/\s]+/|作者\s*\d{4}-\d\d-\d\d|\d+→\d+→\d+|随机(?:抽取?|选取?)?[一二三四五六七八九十\d]+篇')

    def test_routes(self):
        audit = ROOT / 'references/audit'
        checks = json.loads(read(audit / 'checks.json'))['checks']
        self.assertEqual([c['id'] for c in checks], [f'S{i:02d}' for i in range(1, 85)])
        routing = read(audit / 'routing.md')
        for c in checks:
            with self.subTest(check=c['id']):
                self.assertIn("| {id} | {name} | {owner} |".format(**c), routing)
                self.assertIn('| ' + c['owner'] + ' |', routing)
                self.assertTrue(c['actions'] and c['verify_effect'])
