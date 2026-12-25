"""HWP(한글 5.x) 문서의 본문 텍스트를 뽑는다.

사용법: python hwp_text.py <입력.hwp> [출력.txt]
출력 파일을 주지 않으면 표준 출력으로 쓴다. 필요 패키지: olefile
표 안의 글도 문단으로 나오지만 칸 구분은 사라진다.
"""
import struct
import sys
import zlib

import olefile

PARA_TEXT = 67  # HWPTAG_PARA_TEXT


CHAR_CONTROLS = {0, 10, 13} | set(range(24, 32))  # 1글자짜리 제어 문자


def _decode_para(raw: bytes) -> str:
    """PARA_TEXT 레코드를 글자로 바꾼다. 인라인·확장 컨트롤(8 wchar)은 건너뛴다."""
    chars = struct.unpack("<%dH" % (len(raw) // 2), raw[: len(raw) // 2 * 2])
    out, i = [], 0
    while i < len(chars):
        code = chars[i]
        if code >= 32:
            out.append(chr(code))
            i += 1
        elif code in CHAR_CONTROLS:
            if code in (10, 13):
                out.append("\n")
            elif code == 24:
                out.append("-")
            elif code in (30, 31):
                out.append(" ")
            i += 1
        else:
            if code == 9:
                out.append("\t")
            i += 8
    return "".join(out).strip()


def hwp_text(path: str) -> str:
    ole = olefile.OleFileIO(path)
    header = ole.openstream("FileHeader").read()
    compressed = header[36] & 1
    if header[36] & 2:
        raise SystemExit("암호가 걸린 HWP는 읽을 수 없습니다. 한글에서 암호를 풀고 다시 저장해 주세요.")
    sections = sorted(
        (e for e in ole.listdir() if e[0] == "BodyText"),
        key=lambda e: int(e[1].replace("Section", "")),
    )
    paras = []
    for entry in sections:
        data = ole.openstream(entry).read()
        if compressed:
            data = zlib.decompress(data, -15)
        i = 0
        while i + 4 <= len(data):
            head = struct.unpack_from("<I", data, i)[0]
            tag, size = head & 0x3FF, (head >> 20) & 0xFFF
            i += 4
            if size == 0xFFF:
                size = struct.unpack_from("<I", data, i)[0]
                i += 4
            if tag == PARA_TEXT:
                cleaned = _decode_para(data[i:i + size])
                if cleaned:
                    paras.append(cleaned)
            i += size
    return "\n".join(paras)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    result = hwp_text(sys.argv[1])
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            f.write(result)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(result)
