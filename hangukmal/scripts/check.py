#!/usr/bin/env python3
"""한국어 글에서 고칠 곳을 찾고, 고친 뒤 숫자·조건·강도가 바뀌지 않았는지 견준다."""
import argparse, collections, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STYLES = {
    '합니다체': re.compile(r'(니다|니까|십시오)(?=["\'”’)]*[.!?…]|["\'”’)]*$)'),
    '해요체': re.compile(r'[가-힣]요(?=["\'”’)]*[.!?…]|["\'”’)]*$)'),
    '한다체': re.compile(r'(?<!니)다(?=["\'”’)]*[.!?…]|["\'”’)]*$)'),
}
FORCE = re.compile(r'반드시|절대|최대|최소|이상|이하|미만|초과|까지|마다|제외|모든|모두|항상|동안|직후|직전|다음|이번|(?<=[가-힣\d])만(?=[\s,.)]|$)')
NEG = re.compile(r'않|못|없|불가|금지|아니|안 ')
NUM = re.compile(r'\d+(?:[.,:]\d+)*\s*(?:%|퍼센트|[가-힣]{1,2})?')


def clean(text):
    """코드와 주소는 검사하지 않는다. 줄 수는 그대로 둔다."""
    text = re.sub(r'^(```|~~~).*?^\1', lambda m: '\n' * m.group().count('\n'), text, flags=re.S | re.M)
    return re.sub(r'`[^`\n]*`|https?://\S+', ' ', text)


def settings(folder='.'):
    p = Path(folder) / '.hangukmal.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}


def check(text, ui=False, extra=None):
    extra = extra or {}
    rules = json.loads((HERE / 'rules.json').read_text(encoding='utf-8')) + extra.get('rules', [])
    keep = [k for k in extra.get('keep', []) if k]
    out, body = [], clean(text)
    for n, line in enumerate(body.split('\n'), 1):
        for r in rules:
            if r.get('ui') and not ui or r.get('keep') and re.search(r['keep'], line):
                continue
            for m in re.finditer(r['find'], line):
                if not any(k in m.group() for k in keep):
                    out.append((n, r['level'], r.get('kind', '내 기준'), m.group().strip(), r['say']))
    n = collections.Counter(k for line in body.split('\n') for k, p in STYLES.items() if p.search(line.strip()))
    mixed = dict(n) if len(n) > 1 else {}
    return sorted(out), mixed


def diff(a, b):
    """뜻을 바꾸기 쉬운 것만 센다. 숫자는 뒤에 붙은 단위까지 본다."""
    out = []
    for name, p in (('숫자', NUM), ('조건과 강도', FORCE), ('부정', NEG)):
        def count(t):
            found = (re.sub(r'\s', '', m.group()) for m in p.finditer(t))
            if name == '숫자':
                found = (re.match(r'[\d.,:]+', x).group().rstrip('.,:') for x in found)
            elif name == '부정':
                found = ('부정' for _ in found)
            return collections.Counter(found)
        x, y = count(a), count(b)
        gone, new = x - y, y - x
        if gone or new:
            show = lambda c: ', '.join(f'{k}×{v}' if v > 1 else k for k, v in c.items()) or '없음'
            out.append(f'{name}: 사라짐 {show(gone)} / 생김 {show(new)}')
    return out


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('files', nargs='+')
    p.add_argument('--ui', action='store_true', help='화면 문구용 검사 추가')
    p.add_argument('--diff', action='store_true', help='앞 파일과 뒤 파일의 뜻이 같은지 견줌')
    p.add_argument('--strict', action='store_true', help='"고침"이 있으면 실패로 끝냄')
    a = p.parse_args(argv)
    read = lambda f: Path(f).read_text(encoding='utf-8-sig')
    if a.diff:
        if len(a.files) != 2:
            p.error('--diff에는 파일이 두 개 필요합니다.')
        found = diff(read(a.files[0]), read(a.files[1]))
        print('\n'.join(found) or '숫자, 조건, 부정이 그대로입니다.')
        return 1 if found else 0
    fix = 0
    for f in a.files:
        found, mixed = check(read(f), a.ui, settings())
        for n, level, kind, word, say in found:
            fix += level == '고침'
            print(f'{f}:{n} [{level}] {kind}: "{word}" ⇒ {say}')
        if mixed:
            print(f'{f} [살핌] 말투가 섞임: ' + ', '.join(f'{k} {v}줄' for k, v in mixed.items()))
        if not found and not mixed:
            print(f'{f} 걸린 곳이 없습니다.')
    return 1 if a.strict and fix else 0


if __name__ == '__main__':
    sys.exit(main())
