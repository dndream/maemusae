import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'hangukmal' / 'scripts'))
from check import check, diff


def kinds(text, **k):
    return {x[2] for x in check(text, **k)[0]}


class Check(unittest.TestCase):
    def test_finds(self):
        for text, kind in [('화면에 보여지는 글', '번역투'), ('수정하는 것이 가능합니다', '번역투'), ('성공적으로 저장했습니다', 'AI 티'),
                           ('철수이(가) 떠났다', '조사'), ('조용히 실패한다', '직역'), ('몇일 뒤에 할께요', '맞춤법'), ('골절 — 방어 불가', '기호')]:
            self.assertIn(kind, kinds(text), text)

    def test_leaves_natural_text(self):
        for text in ['저장했습니다.', '글자가 잘 보인다.', '빵이 만들어지는 동안 기다렸다.', '3턴 동안 피해를 2 받는다.',
                     '이 일은 며칠 걸린다.', '브랜치를 만들고 커밋했다.', '저장됨', '알림 꺼짐']:
            self.assertEqual(check(text, ui=True), ([], {}), text)

    def test_skips_code_and_links(self):
        self.assertEqual(check('```\n성공적으로 — 되어진\n```\n`몇일` https://a.b/—')[0], [])

    def test_line_number_after_code(self):
        self.assertEqual(check('```\na\n```\n성공적으로 끝')[0][0][0], 4)

    def test_mixed_style(self):
        self.assertEqual(check('저장했습니다.\n다시 눌러 주세요.\n피해를 준다.')[1], {'합니다체': 1, '해요체': 1, '한다체': 1})
        self.assertEqual(check('저장했습니다.\n끝났습니다.')[1], {})

    def test_ui_only(self):
        self.assertNotIn('끊긴 문장', kinds('서버가 받아 주지 않음'))
        self.assertIn('끊긴 문장', kinds('서버가 받아 주지 않음', ui=True))

    def test_own_rules(self):
        self.assertEqual(check('잔여 횟수', extra={'keep': ['잔여']})[0], [])
        self.assertEqual(check('데미지 3', extra={'rules': [{'find': '데미지', 'say': '피해', 'level': '고침'}]})[0][0][4], '피해')


class Diff(unittest.TestCase):
    def test_same_meaning(self):
        self.assertEqual(diff('3턴 — 턴당 2 피해, 중첩 불가', '3턴에 걸쳐 피해를 2씩 받는다. 중첩되지 않는다.'), [])

    def test_changes(self):
        self.assertTrue(diff('최대 3회', '최대 4회'))
        self.assertTrue(diff('최대 3회', '3회'))
        self.assertTrue(diff('막을 수 없다', '막을 수 있다'))


if __name__ == '__main__':
    unittest.main()
