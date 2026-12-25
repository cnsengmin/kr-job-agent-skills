"""지원서(이력서 글·자기소개서·지원 문자) 제출 전 점검.

사용법:
  python check_application.py draft.txt [--posting posting.txt] [--limit 700] [--no-space]
                              [--companies "회사A,회사B"] [--ngram 5] [--json]

표준 라이브러리만 쓴다. 판단은 사람이 한다: 이 스크립트는 찾은 것을 보여 줄 뿐이다.
"""
import argparse
import json
import re
import sys

# 개인정보 패턴: 지원서에 넣으면 안 되거나(주민번호·계좌) 넣었는지 알아야 하는 것(전화·메일)
PII_PATTERNS = {
    "주민등록번호": (re.compile(r"(?<!\d)\d{6}\s*-\s*[1-8]\d{6}(?!\d)"), "넣지 않는다"),
    "계좌번호 모양": (re.compile(r"(?<!\d)\d{3,6}-\d{2,6}-\d{2,7}(?:-\d{1,3})?(?!\d)"), "전화번호가 아니면 넣지 않는다"),
    "휴대전화": (re.compile(r"(?<!\d)01[016789][-\s.]?\d{3,4}[-\s.]?\d{4}(?!\d)"), "칸이 요구할 때만"),
    "이메일": (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "칸이 요구할 때만"),
    "생년월일": (re.compile(r"(?:19|20)\d{2}\s*[.년/-]\s*\d{1,2}\s*[.월/-]\s*\d{1,2}\s*일?\s*(?:생|출생)"), "블라인드 공고면 지운다"),
}

# 상투어·번역투. (찾을 말, 이유)
CLICHES = [
    ("최선을 다하겠습니다", "다짐 대신 할 일을 구체적으로"),
    ("열정", "근거 없는 성격 표현"),
    ("성실하고 책임감", "근거 없는 성격 표현"),
    ("귀사의 발전에", "자기소개서 상투구"),
    ("이바지하", "자기소개서 상투구"),
    ("다양한 경험을 통해", "어떤 경험인지 쓴다"),
    ("소중한 경험", "무엇을 했는지 쓴다"),
    ("많은 것을 배웠", "무엇을 배웠는지 쓴다"),
    ("누구보다", "근거 없는 최상급"),
    ("에 있어서", "번역투"),
    ("를 통해", "번역투가 연달아 나오면 줄인다"),
    ("을 통해", "번역투가 연달아 나오면 줄인다"),
    ("할 수 있었습니다", "번역투가 연달아 나오면 줄인다"),
    ("라고 생각합니다", "반복되면 단정형으로"),
    ("시너지", "유행어"),
    ("역량을 함양", "추상 명사 나열"),
    ("도전적인", "번역투"),
    ("끊임없이", "상투어"),
    ("한 단계 성장", "상투어"),
    ("—", "줄표는 AI 글 표시로 읽히기 쉽다"),
]

WORD_RE = re.compile(r"[0-9A-Za-z가-힣]+")


def count_chars(text: str) -> dict:
    with_space = len(text.replace("\r", "").rstrip("\n"))
    no_space = len(re.sub(r"\s", "", text))
    cp949_bytes = len(text.encode("cp949", errors="replace"))
    return {"공백포함": with_space, "공백제외": no_space, "바이트(cp949)": cp949_bytes}


def words(text: str) -> list:
    return WORD_RE.findall(text)


def strip_josa(word: str) -> str:
    # 조사가 달라도 같은 구절로 잡도록 끝의 흔한 조사 1~2글자를 떼어 본다
    for suf in ("에서", "으로", "에게", "부터", "까지", "처럼", "이며", "하고",
                "을", "를", "이", "가", "은", "는", "에", "의", "와", "과", "도", "로"):
        if len(word) > len(suf) + 1 and word.endswith(suf):
            return word[: -len(suf)]
    return word


def shared_ngrams(draft: str, posting: str, n: int) -> list:
    d = [strip_josa(w) for w in words(draft)]
    p = [strip_josa(w) for w in words(posting)]
    pset = {tuple(p[i:i + n]) for i in range(len(p) - n + 1)}
    raw = words(draft)
    hits, i = [], 0
    while i <= len(d) - n:
        if tuple(d[i:i + n]) in pset:
            j = i + n
            while j < len(d) and tuple(d[j - n + 1:j + 1]) in pset:
                j += 1
            hits.append(" ".join(raw[i:j]))
            i = j
        else:
            i += 1
    return hits


def check(draft: str, posting: str = None, limit: int = None, no_space: bool = False,
          companies: list = None, n: int = 5) -> dict:
    result = {"글자수": count_chars(draft)}
    if limit:
        used = result["글자수"]["공백제외" if no_space else "공백포함"]
        result["제한"] = {"기준": "공백제외" if no_space else "공백포함", "제한": limit,
                        "사용": used, "비율": round(used / limit * 100, 1),
                        "판정": "초과" if used > limit else ("90% 미만(문항형이면 더 채운다)" if used < limit * 0.9 else "적정")}
    pii = []
    for name, (pat, note) in PII_PATTERNS.items():
        for m in pat.finditer(draft):
            if name == "계좌번호 모양" and PII_PATTERNS["휴대전화"][0].fullmatch(m.group()):
                continue
            pii.append({"종류": name, "값": m.group(), "안내": note})
    result["개인정보"] = pii
    found = []
    for phrase, why in CLICHES:
        c = draft.count(phrase)
        if c:
            found.append({"표현": phrase, "횟수": c, "이유": why})
    result["상투어"] = found
    if posting:
        result["공고와 겹치는 구절"] = shared_ngrams(draft, posting, n)
    if companies:
        result["남은 회사명"] = [c for c in companies if c and c in draft]
    return result


def print_report(r: dict) -> None:
    g = r["글자수"]
    print(f"글자수: 공백 포함 {g['공백포함']} / 공백 제외 {g['공백제외']} / {g['바이트(cp949)']}바이트")
    if "제한" in r:
        l = r["제한"]
        print(f"제한({l['기준']}) {l['제한']}자 중 {l['사용']}자, {l['비율']}% → {l['판정']}")
    print(f"\n[개인정보] {len(r['개인정보'])}건")
    for x in r["개인정보"]:
        print(f"  - {x['종류']}: {x['값']} ({x['안내']})")
    print(f"\n[상투어·번역투] {len(r['상투어'])}종")
    for x in r["상투어"]:
        print(f"  - '{x['표현']}' ×{x['횟수']}: {x['이유']}")
    if "공고와 겹치는 구절" in r:
        hits = r["공고와 겹치는 구절"]
        print(f"\n[공고 문구 그대로] {len(hits)}건 (직무 명사·도구 목록이면 괜찮고, 문장이면 다시 쓴다)")
        for h in hits:
            print(f"  - {h}")
    if "남은 회사명" in r:
        print(f"\n[남은 회사명] {', '.join(r['남은 회사명']) or '없음'}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="지원서 제출 전 점검")
    ap.add_argument("draft")
    ap.add_argument("--posting")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--no-space", action="store_true", help="글자수 제한이 공백 제외 기준일 때")
    ap.add_argument("--companies", help="남아 있으면 안 되는 회사명, 쉼표로 구분")
    ap.add_argument("--ngram", type=int, default=5)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    read = lambda p: open(p, encoding="utf-8-sig").read()
    r = check(read(a.draft), read(a.posting) if a.posting else None, a.limit, a.no_space,
              [c.strip() for c in a.companies.split(",")] if a.companies else None, a.ngram)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print_report(r)


if __name__ == "__main__":
    main()
