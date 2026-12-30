# 매무새 (maemusae)

매무새는 AI가 쓴 한국어에서 어색한 곳을 찾아 고치는 스킬과 검사기입니다. 번역투, 직역한 낱말, 섞인 말투, "~함"으로 끊긴 화면 문구, 못 고른 조사(`이(가)`)를 다룹니다. 화면 문구와 게임 설명을 위한 안내가 따로 있습니다.

검사기는 컴퓨터 안에서만 돌고 글을 밖으로 보내지 않습니다. Python 3.10 이상이면 되고 따로 설치할 것은 없습니다.

## 고친 예

| 고치기 전 | 고친 뒤 |
|---|---|
| 저장 실패 — 네트워크 오류 | 인터넷이 끊겨 저장하지 못했습니다. 연결한 뒤 다시 눌러 주세요. |
| 피격 시 잔여 보호막에 대한 50% 감소 효과 적용 | 공격을 받으면 남은 보호막이 50% 줄어든다. |
| 설정에 대한 변경을 성공적으로 진행했습니다 | 설정을 바꿨습니다. |

## 설치

**Claude Code**: `maemusae` 폴더를 `~/.claude/skills/`에 넣습니다. 늘 지키게 하려면 `~/.claude/CLAUDE.md`에 `@~/.claude/skills/maemusae/ALWAYS.md`를 한 줄 적습니다.

**다른 도구**: [ALWAYS.md](maemusae/ALWAYS.md)의 내용을 지시문 칸(`AGENTS.md`, 맞춤 설정)에 붙입니다.

## 검사기

```bash
python maemusae/scripts/check.py 글.md
python maemusae/scripts/check.py --ui 화면문구.txt
python maemusae/scripts/check.py --diff 전.md 후.md
```

`--diff`는 고치는 사이에 숫자, 조건(최대, 이상, 까지), 부정이 바뀌었는지 찾습니다. 뜻이 같다는 보증은 아니므로 마지막에는 직접 읽어야 합니다.

정해진 용어와 내 규칙은 작업 폴더의 `.maemusae.json`에 적습니다. 형식은 [SKILL.md](maemusae/SKILL.md)에 있습니다.

## 출처와 라이선스

짧은 판과 자세한 판을 나누고 검사기를 함께 두는 구성은 [AnIT012/nihongo](https://github.com/AnIT012/nihongo)(MIT)를 참고했습니다. 규칙과 예문, 검사기는 한국어에 맞춰 새로 썼습니다. 이 저장소도 [MIT 라이선스](LICENSE)입니다.
