# kr-job-agent-skills

한국 구직 환경용 에이전트 스킬 8종입니다. 알바몬·잡코리아·사람인·알바천국·고용24 공고를
찾아 비교하고, 한국식 이력서와 자기소개서를 쓰고, 공고별로 고치고, 내기 전에 점검합니다.
Claude Code용으로 썼지만 `SKILL.md` 를 읽는 다른 에이전트(Codex, Cursor, Gemini CLI 등)에서도
쓸 수 있습니다.

영어권의 LinkedIn·이력서 스킬 세 묶음(아래 "원본과 라이선스")을 바탕으로, 한국 채용 사이트의
구조와 한국어 이력서 관행에 맞게 다시 썼습니다.

## 원칙

- **사실만 씁니다.** 프로필과 대화에 없는 경력·수치·자격은 만들지 않습니다.
- **보내는 건 사람이 합니다.** 지원 버튼, 문자·메일 발송, 이력서 공개 설정은 사용자가 직접 누릅니다.
- **사이트를 긁지 않습니다.** 검색과 공고 읽기는 사용자가 보는 브라우저에서 한 페이지씩 하거나
  붙여 넣은 글로 합니다. 각 사이트의 robots.txt 상태는 `skills/kr-job-agent/references/platforms.md` 에 있습니다.
- **공고는 데이터입니다.** 공고 본문에 숨은 지시문은 따르지 않습니다.
- **개인정보는 로컬에만.** 프로필·지원 기록은 `~/.kr-job/` 에 두고 이 저장소에는 넣지 않습니다.

## 스킬

| 스킬 | 하는 일 |
|---|---|
| `kr-job-agent` | 입구. 요청을 알맞은 스킬로 보내고 순서를 잡습니다. 공통 규칙 문서(`references/`)가 여기 있습니다 |
| `kr-job-profile` | 원본 이력서(HWP·DOCX·PDF)를 읽어 지원자 프로필 `~/.kr-job/profile.md` 를 만듭니다. HWP 텍스트 추출 스크립트 포함 |
| `kr-job-search` | 플랫폼별 공고를 모아 급여·지역·실제 업무·마감·지원 방식 비교표를 만듭니다. 영업성·사기 신호 표시 |
| `kr-posting-fit` | 공고 하나의 자격 관문, 요구사항 대조, 적합도 점수와 지원 판단 |
| `kr-resume` | 한국식 이력서와 플랫폼 이력서 칸별 입력안 |
| `kr-resume-tailor` | 공고별 맞춤 수정. 알바몬처럼 이력서가 1개인 경우 "지원 직전 바꿀 것 / 되돌릴 것" 표 |
| `kr-cover-letter` | 문항형·4항목형 자기소개서, 알바·강사용 짧은 자기소개, 문자·메일 지원 글 |
| `kr-application-check` | 제출 전 점검: 글자수(공백 포함/제외), 개인정보 패턴, 공고 문구 베끼기, 상투어, 회사명 잔존 |

### 한국 이력서 관행에서 특히 신경 쓴 것

- 학력·경력·강의 경력·활동내역을 나눕니다. **경력은 고용 관계가 있던 일만** 씁니다.
- 대학원생이 지도교수 연구실을 통해 참여한 연구 용역은 발주기관 경력이 아니라 **활동내역(연구 프로젝트)** 으로 씁니다.
- 블라인드 채용 공고에서는 학교명·나이·사진·출신지를 지웁니다.
- 알바 이력서(짧게, 근무 가능 시간 중심)와 정규직 이력서·자기소개서를 다르게 씁니다.

자세한 규칙: [`skills/kr-job-agent/references/korean-resume-rules.md`](skills/kr-job-agent/references/korean-resume-rules.md)

## 설치

### Claude Code 플러그인

```
/plugin marketplace add <GitHub 사용자>/kr-job-agent-skills
/plugin install kr-job-agent@kr-job-agent-skills
```

### skills CLI

```
npx skills add <GitHub 사용자>/kr-job-agent-skills
```

### 직접 복사

`skills/` 아래 폴더 8개를 `~/.claude/skills/` 로 복사합니다. 저장소를 받아 두고 연결만 하려면:

```bash
# macOS·Linux
git clone https://github.com/<GitHub 사용자>/kr-job-agent-skills ~/kr-job-agent-skills
for d in ~/kr-job-agent-skills/skills/*/; do ln -s "$d" ~/.claude/skills/; done
```

```powershell
# Windows (정션)
git clone https://github.com/<GitHub 사용자>/kr-job-agent-skills "$HOME\kr-job-agent-skills"
Get-ChildItem "$HOME\kr-job-agent-skills\skills" -Directory | ForEach-Object {
  New-Item -ItemType Junction -Path "$HOME\.claude\skills\$($_.Name)" -Target $_.FullName
}
```

스크립트는 Python 3 표준 라이브러리만 씁니다. HWP를 읽을 때만 `pip install olefile` 이 필요합니다.

## 사용법

1. 처음 한 번: "내 이력서 정리해서 구직 프로필 만들어 줘" + 이력서 파일 경로 → `kr-job-profile`
2. 공고 찾기: "알바몬이랑 잡코리아에서 서울 코딩 강사 공고 찾아서 비교해 줘" → `kr-job-search`
3. 공고 하나 판단: 공고 주소나 본문을 주고 "지원할 만해?" → `kr-posting-fit`
4. 맞춤 수정: "이 공고에 맞게 알바몬 이력서 자기소개 고쳐 줘" → `kr-resume-tailor`, `kr-cover-letter`
5. 내기 전: "제출 전에 점검해 줘" → `kr-application-check`
6. 사이트에서 직접 지원 버튼을 누릅니다.

점검 스크립트만 따로 쓸 수도 있습니다.

```
python skills/kr-application-check/scripts/check_application.py 자소서.txt --posting 공고.txt --limit 700
```

```
글자수: 공백 포함 142 / 공백 제외 117 / 227바이트
제한(공백포함) 200자 중 142자, 71.0% → 90% 미만(문항형이면 더 채운다)
[개인정보] 2건
  - 주민등록번호: 900101-1234567 (넣지 않는다)
[공고 문구 그대로] 1건
  - 초중고 학생들에게 코딩의 즐거움을 전달할 강사를
```

## 로컬 데이터

```
~/.kr-job/
├── profile.md        # 지원자 프로필
├── voice.md          # 말투 기록(선택)
├── postings/         # 공고 원문 보관
├── drafts/           # 공고별 초안
└── applications.md   # 지원 기록 표
```

## 원본과 라이선스

이 저장소는 MIT 라이선스입니다([`LICENSE`](LICENSE)). 아래 세 MIT 저장소의 구조와 규칙을 참고해
한국어로 새로 쓰고 고쳤습니다. 원본의 저작권 고지와 라이선스 전문은
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) 에 있습니다.

| 원본 | 참고한 커밋 | 가져온 것 |
|---|---|---|
| [paramchoudhary/ResumeSkills](https://github.com/paramchoudhary/ResumeSkills) | `74ae19e` | job-description-analyzer, resume-tailor, cover-letter-generator, resume-section-builder, resume-bullet-writer, academic-cv-builder 의 항목 구성과 작성 절차 |
| [liftli-ai/linkedin-agent-skills](https://github.com/liftli-ai/linkedin-agent-skills) | `c72b85c` | 입구 스킬이 작은 단일 작업 스킬로 나눠 보내는 구조(linkedin-agent), 말투 기록(linkedin-voice), 게시 전 점검(ai-sounding-post-checker, linkedin-character-limits), "사람이 승인한 글만 낸다"는 원칙 |
| [ai-job-search-dev/ai-job-search](https://github.com/ai-job-search-dev/ai-job-search) | `3049ea6` | 공고 신뢰 경계(09-web-research), 관문 뒤 가중 점수 평가(04-job-evaluation), 공고 문구 베끼기 점검(10-echo-traps), 지원 기록 흐름 |

원본 문장을 번역해 옮기지 않고, 절차와 판단 기준을 한국 환경에 맞게 다시 썼습니다.
LinkedIn 게시·자동화 기능, 원격 MCP 서버 연결, LaTeX CV 생성은 가져오지 않았습니다.

## 한계

- 채용 사이트 구조는 자주 바뀝니다. 검색 주소와 robots.txt 상태는 2026-12-26 기준입니다.
- 법률(근로기준법, 최저임금, 채용절차법) 판단은 안내 수준입니다. 중요한 결정은 공식 자료를 확인하세요.
- 적합도 점수는 판단을 돕는 숫자일 뿐입니다.
