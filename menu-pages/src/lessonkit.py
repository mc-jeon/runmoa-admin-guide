"""lessonkit — 단계별 따라 하기 교안(HTML 1파일) 생성 도구.

사용법(빌드 스크립트에서):
    import sys; sys.path.insert(0, "<이 파일이 있는 폴더>")
    from lessonkit import *
    pages = [Page("home", "", "홈", hero(...) + wrap(...)), Page("p1", "1", "첫 단계", wrap(section(...) + step(...)))]
    build("out/index.html", pages, title=..., brand=..., site_url=..., og=...)

설계 원칙 (references/style-guide.md 참고)
- 디자인: 파스텔 그라데이션 히어로 · 둥근 카드 · 분홍 번호. 탭마다 색 계열(Page.accent: p 보라 / o 주황 / g 청록 / t 회색).
- 모든 탭 맨 아래에 '← 이전 / 다음 →' 버튼이 build()에서 자동으로 붙는다(탭 순서 기준, 따로 만들지 않는다).
- 단계 카드의 '1 / 3' 진행 표시·진행 막대, toc()의 단계 바로가기 칩도 build()가 탭별로 자동 계산한다.
- 모든 화면 텍스트는 E()로 이스케이프. 의도한 HTML 조각만 문자열로 이어 붙인다.
- 그림(모형 화면)은 항상 폭 DESIGN_W(560px)로 그린 뒤 칸 폭에 맞게 확대·축소한다 → PC·휴대폰에서 팝업 위치가 같다. 휴대폰에서는 탭하면 확대.
- 모형 화면의 분홍 번호(mk)는 바로 옆 '따라 하기' 번호와 같은 숫자를 쓴다.
- shots/<그림ID>.png 가 있으면 실제 캡처가 자동으로 모형을 대신한다.
"""
from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = html.escape
DESIGN_W = 560

# ───────────────────────────── 기본 조각 ─────────────────────────────

def mk(text: str, n, block: bool = False) -> str:
    """분홍 테두리 + 번호 배지. text는 이미 HTML이어도 됨(이스케이프는 호출자가).
    목록(ul)·상자처럼 블록 요소에 번호를 달 때는 block=True."""
    tag = "div" if block else "span"
    return f'<{tag} class="mk" data-n="{n}">{text}</{tag}>'


def ui(label: str) -> str:
    """본문에서 화면 속 버튼·메뉴 이름 표기."""
    return f"<span class='ui'>{E(label)}</span>"


def kbd(*keys: str) -> str:
    return "+".join(f"<kbd>{E(k)}</kbd>" for k in keys)


def box(kind: str, title: str, body_html: str) -> str:
    """kind: ok / warn / no / info"""
    return f'<div class="box {kind}"><b>{E(title)}</b> {body_html}</div>'


def table(headers, rows, raw=False) -> str:
    cell = (lambda v: v) if raw else (lambda v: E(str(v)))
    head = "".join(f"<th>{E(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{cell(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="t"><tr>{head}</tr>{body}</table>'


def flow(items) -> str:
    """[(굵은 제목, 설명), ...] → 화살표 흐름도"""
    parts = []
    for i, (t, d) in enumerate(items):
        if i:
            parts.append('<div class="ar">→</div>')
        parts.append(f'<div class="fs"><b>{E(t)}</b>{E(d)}</div>')
    return f'<div class="flow">{"".join(parts)}</div>'


def cards(items, cols=4) -> str:
    """[(아이콘, 제목, 설명HTML), ...]"""
    inner = "".join(f'<div class="card"><div class="ic">{ic}</div><h3>{E(t)}</h3>{d}</div>' for ic, t, d in items)
    return f'<div class="grid g{cols}">{inner}</div>'


def section(title: str, sub: str = "", eyebrow: str = "") -> str:
    """큰 제목. eyebrow를 주면 제목 위에 작은 색 꼬리표(예: 'STEP 1 · 개념')가 붙는다."""
    eb = f'<div class="eyebrow">{E(eyebrow)}</div>' if eyebrow else ""
    return f'{eb}<h2 class="sec">{E(title)}{f"<small>{E(sub)}</small>" if sub else ""}</h2>'


def wrap(inner: str, pc_note: str | None = None) -> str:
    """페이지 본문 래퍼. pc_note를 주면 휴대폰에서만 보이는 'PC에서 실습' 안내를 맨 위에 넣는다."""
    note = f'<div class="box warn pc-note"><b>💻 실습은 PC에서</b> {pc_note}</div>' if pc_note else ""
    return f'<div class="wrap">{note}{inner}</div>'


def hero(eyebrow: str, title_html: str, desc: str, pills=(), art=()) -> str:
    """탭 맨 위 제목 영역(모든 탭에 하나씩 권장). title_html 안에서 강조할 부분은 <em>…</em>(그라데이션 글자).
    pills: 키워드 칩 ('설치 0개', '5초 인트로', …) / art: 오른쪽 떠 있는 타일 최대 4개 [(아이콘, 라벨), …]
    art가 없으면 한 단으로 넓게 쓴다. 휴대폰에서는 art가 숨겨진다."""
    pl = f'<div class="pills">{"".join(f"<span>{E(p)}</span>" for p in pills)}</div>' if pills else ""
    txt = f'<div class="hero-txt"><div class="eb">{E(eyebrow)}</div><h1>{title_html}</h1><p>{E(desc)}</p>{pl}</div>'
    if not art:
        return f'<div class="hero"><div class="hero-in one">{txt}</div></div>'
    tiles = "".join(f'<div class="tile {c}"><span class="ti">{ic}</span>{E(lb)}</div>' for c, (ic, lb) in zip("abcd", art))
    pic = (f'<div class="hero-art"><span class="orb o1"></span><span class="orb o2"></span><span class="orb o3"></span>'
           f'<div class="art">{tiles}</div></div>')
    return f'<div class="hero"><div class="hero-in">{txt}{pic}</div></div>'


def downloads(links) -> str:
    """[(href, 라벨, 'g'|''), ...]"""
    return "".join(f'<a class="dl {cls}" href="{E(h)}" download>{E(l)}</a>' for h, l, cls in links)


def tip(kind: str, html_: str) -> str:
    """짧은 색 안내 줄. kind: p(보라) / o(주황) / g(청록) / y(노랑) / r(빨강)"""
    return f'<div class="tip tip-{kind}">{html_}</div>'


def lecture(body_html: str, title: str = "🎤 강사 멘트") -> str:
    """강사가 말로 설명하는 핵심(왼쪽 색 막대 상자). 복습할 때 이 상자만 읽어도 흐름이 잡히게 쓴다.
    body_html은 <p>…</p> 여러 개 또는 글 한 덩어리(자동으로 <p>로 감쌈)."""
    body = body_html if body_html.lstrip().startswith("<p") else f"<p>{body_html}</p>"
    return f'<div class="lec"><div class="lh">{E(title)}</div>{body}</div>'


def toc() -> str:
    """이 탭의 단계 바로가기 칩(번호 + 제목). build()가 그 탭에 있는 step()들로 자동으로 채운다. 히어로 다음, 첫 단계 앞에 둔다."""
    return "@@TOC@@"


def quiz(items) -> str:
    """O/X 확인 퀴즈. items=[(질문, 'O'|'X', 해설HTML), …] — 누르면 정답·해설이 펼쳐진다."""
    out = []
    for i, (q, a, why) in enumerate(items, 1):
        out.append(f'<details><summary><span class="q">Q{i}</span>{E(q)}<span class="ox">O / X ▾</span></summary>'
                   f'<div class="ans"><span class="x">{E(a)}</span>{why}</div></details>')
    return f'<div class="quiz">{"".join(out)}</div>'


def takeaways(title: str, items) -> str:
    """탭 끝 '여기서 가져가는 것' 요약(체크 목록). items: 글 목록(HTML 허용)"""
    return f'<div class="del"><h4>{E(title)}</h4><ul>{"".join(f"<li>{t}</li>" for t in items)}</ul></div>'


HOWTO_DEFAULT = [
    ("🧭", "① 탭 이동", "위쪽 탭이나 맨 아래 [다음 →] 버튼으로 넘깁니다. 동그란 단계 번호를 누르면 그 단계로 갑니다."),
    ("📋", "② 복사해서 붙여넣기", "검은 상자의 <b>복사</b>를 눌러 그대로 붙여넣습니다. <b>[ ]</b> 칸은 내 내용으로 바꿉니다."),
    ("🔴", "③ 화면의 분홍 번호", "단계 설명의 번호와 화면 속 분홍 번호가 같습니다. 번호 순서대로 누르면 됩니다."),
    ("🎤", "④ 강사 멘트", "왼쪽 색 막대 상자는 강사가 말로 설명하는 핵심입니다. 복습할 때 이 상자만 읽어도 됩니다."),
]


def howto(title: str = "📘 이 교안 사용법: 보고, 복사하고, 붙여넣기", items=None) -> str:
    """홈 탭의 '교안 사용법' 4칸. items=[(아이콘, 제목, 설명HTML), …] 없으면 기본 4칸."""
    cards_ = "".join(f'<div class="howto-card"><div class="hc-ico">{ic}</div><h4>{E(t)}</h4><p>{d}</p></div>'
                     for ic, t, d in (items or HOWTO_DEFAULT))
    return f'<div class="howto"><h3>{E(title)}</h3><div class="howto-grid">{cards_}</div></div>'


def course_flow(items) -> str:
    """홈 탭의 과정 흐름 카드(누르면 그 탭으로 이동). items=[(아이콘, '1교시 · 20분', 제목, 설명HTML, 이동할 탭 id 또는 None), …]
    색은 보라→파랑→주황→청록→노랑 순서로 자동."""
    out = []
    for i, (ic, wn, t, d, pid) in enumerate(items):
        go = f' data-go="{E(pid)}"' if pid else ""
        out.append(f'<div class="fl fl-{i % 5 + 1}"{go}><div class="ico">{ic}</div><div class="wnum">{E(wn)}</div>'
                   f'<div class="wt">{E(t)}</div><div class="ws">{d}</div></div>')
    return f'<div class="cflow">{"".join(out)}</div>'


# ───────────────────────────── 단계 카드 ─────────────────────────────

def step(no: str, title: str, goal: str, todo: list, ok: str | None = None, stuck: str | None = None,
         figure: str = "", extra: str = "", one: bool = False, time: str | None = None) -> str:
    """교안의 기본 단위(단계 카드).
    no: '1-2' 같은 단계 번호 / goal: 이 단계로 얻는 것 한 문장 / time: '5분'처럼 걸리는 시간(⏱ 칩)
    todo: 따라 하기(번호는 분홍 동그라미로 자동). 항목은 HTML 글, 또는 (굵은 동작, 작은 설명) 튜플
    ok: '성공하면' 화면에 보이는 것 / stuck: '막히면' 해결법 / figure: fig(...)들 / extra: 코드·프롬프트·강사 멘트·안내
    머리줄의 '1 / 3' 진행 표시와 진행 막대는 build()가 탭별로 채운다.
    """
    lis = "".join(f'<li><strong>{t[0]}</strong><span class="sub">{t[1]}</span></li>' if isinstance(t, tuple) else f"<li>{t}</li>"
                  for t in todo)
    left = (f'<div><div class="goal">🎯 {goal}</div><ol class="do">{lis}</ol>{extra}'
            f'{f"<div class=okline>{ok}</div>" if ok else ""}{f"<div class=stuck>{stuck}</div>" if stuck else ""}</div>')
    body = f'<div class="step-b{" one" if one or not figure else ""}">{left}{f"<div>{figure}</div>" if figure else ""}</div>'
    chip = f'<span class="chip-t">⏱ {E(time)}</span>' if time else ""
    return (f'<section class="step" id="s{E(no)}" data-title="{E(title)}"><div class="step-h"><span class="no">{E(no)}</span>'
            f'<h3>{E(title)}</h3>{chip}<span class="tc-cnt">@@CNT@@</span></div>'
            f'<div class="prog"><i style="width:@@PCT@@"></i></div>{body}</section>')


def figs(*figures: str) -> str:
    """한 단계에 그림 여러 장"""
    return "<div style='height:10px'></div>".join(figures)


def fig(sid: str, cap: str, inner: str) -> str:
    """그림(모형 화면). sid는 'm1-03'처럼 고유하게 — 실제 캡처 파일명(shots/<sid>.png)과 촬영 목록에 쓰인다."""
    return (f'<figure class="shot" data-shot="{E(sid)}" data-cap="{E(cap)}"><div class="mock">{inner}</div>'
            f'<figcaption><span>{E(cap)}<span class="zoom-hint"> · 탭하면 크게 보기 🔍</span></span>'
            f'<span class="sid">{E(sid)}</span></figcaption></figure>')


def code_block(title: str, path: str | Path | None = None, text: str | None = None, cid: str = "code",
               download_href: str | None = None, tall: bool = False, wrap: bool = False) -> str:
    """코드 상자 + 전체 복사(+내려받기). path를 주면 실제 파일 내용을 그대로 넣는다(교안·코드 불일치 방지).
    wrap=True: 긴 안내문·실습 문구처럼 코드가 아닌 글은 줄바꿈해서 보여준다(복사 내용은 그대로)."""
    src = Path(path).read_text(encoding="utf-8") if path else (text or "")
    dl = f'<a class="file-btn" href="{E(download_href)}" download>📥 내려받기</a> ' if download_href else ""
    cls = "code" + (" tall" if tall else "") + (" wraptext" if wrap else "")
    return (f'<div class="{cls}"><div class="code-top"><span>{E(title)} · {len(src.splitlines())}줄</span>'
            f'<span>{dl}<button class="copy-btn" data-copy="{E(cid)}">📋 전체 복사</button></span></div>'
            f'<pre id="{E(cid)}">{E(src)}</pre></div>')


_uid = [0]


def prompt(text: str, label: str = "AI에게 보낼 글", tag: str | None = None, file_name: str | None = None,
           try_title: str | None = None) -> str:
    """AI에 붙여넣을 프롬프트 상자(검은 상자 + 📋 복사). [대괄호]는 사용자가 바꿀 부분 → 노란 글자로 강조(복사 내용은 그대로).
    label: 상자 이름('지시문 A · 첫 영상') / tag: 붙여넣을 곳('Claude', 'ChatGPT') / file_name: 주면 '📥 파일로 받기'(.txt) 버튼
    try_title: 주면 색 테두리 '✍️ 바로 해 보기' 틀로 감싼다(예: try_title='✍️ 바로 해 보기')."""
    _uid[0] += 1
    pid = f"pf-{_uid[0]}"
    body = re.sub(r"(\[[^\]\n]{1,40}\])", r'<span class="hi">\1</span>', E(text))
    tg = f'<span class="tag">{E(tag)}</span>' if tag else ""
    fb = f'<button class="file-btn" type="button" data-file="{pid}" data-name="{E(file_name)}">📥 파일로 받기</button>' if file_name else ""
    box_ = (f'<div class="pbox prompt"><div class="pbox-top"><span class="lbl">{E(label)}</span>{tg}{fb}'
            f'<button class="copy-btn" type="button" data-copy-text>📋 복사</button></div><pre id="{pid}">{body}</pre></div>')
    return f'<div class="try"><div class="tt">{E(try_title)}</div>{box_}</div>' if try_title else box_


# ───────────────────────────── 모형 화면 부품 ─────────────────────────────

def dropdown(items, align: str = "left", width: int | None = None, left=None, top=None) -> str:
    """펼친 메뉴. items: ['항목', ('표시할 항목', 번호), '-'(구분선)]
    menubar(dd_for=...)로 넘기면 해당 메뉴 바로 아래에 붙는다(오른쪽 끝 메뉴는 align='right')."""
    out = []
    for it in items:
        if it == "-":
            out.append("<hr>")
            continue
        text, n = it if isinstance(it, tuple) else (it, None)
        out.append(f'<div class="{"on" if n else ""}">{mk(E(text), n) if n else E(text)}</div>')
    w = f"min-width:{width}px;" if width else ""
    pos = f"left:{left}px;top:{top}px;" if left is not None else ("right:0;top:100%;" if align == "right" else "left:0;top:100%;")
    return f'<div class="dd" style="{pos}{w}">{"".join(out)}</div>'


def menubar(menus, marks: dict | None = None, dd_for: tuple | None = None) -> str:
    """메뉴 줄. marks={'파일': 1}, dd_for=('파일', dropdown(...))"""
    marks = marks or {}
    out = []
    for m in menus:
        n = marks.get(m)
        dd = dd_for[1] if dd_for and dd_for[0] == m else ""
        label = mk(E(m), n) if n else E(m)
        out.append(f'<span class="{"on" if n or dd else ""}" style="position:relative">{label}{dd}</span>')
    return f'<div class="gs-menu">{"".join(out)}</div>'


def dialog(title: str, body_html: str, buttons_html: str) -> str:
    """화면 위에 뜨는 확인 창(반투명 배경 포함) — overlay 인자로 넘긴다. title은 글자(자동 이스케이프), body·buttons는 HTML."""
    return (f'<div class="dlg-back"><div class="dlg"><h4>{E(title)}</h4><div>{body_html}</div>'
            f'<div class="btns">{buttons_html}</div></div></div>')


def gbtn(label: str, primary=False, n=None) -> str:
    b = f'<span class="gbtn{" p" if primary else ""}">{E(label)}</span>'
    return mk(b, n) if n else b


def grid(rows, colors: dict | None = None, ncols: int | None = None, header_row=True) -> str:
    """스프레드시트 격자. rows[0]은 머리행. True/False는 체크박스로 표시. colors={행번호: '#색'}"""
    colors = colors or {}
    ncols = ncols or max(len(r) for r in rows)
    letters = "ABCDEFGHIJKLMNOP"[:ncols]
    head = '<tr><th class="rn"></th>' + "".join(f"<th>{c}</th>" for c in letters) + "</tr>"
    body = []
    for i, r in enumerate(rows):
        cells = []
        for j in range(ncols):
            v = r[j] if j < len(r) else ""
            v = '<span class="cb on"></span>' if v is True else '<span class="cb"></span>' if v is False else E(str(v))
            bg = colors.get((i, j)) or colors.get(i)
            cells.append(f'<td style="{f"background:{bg}" if bg else ""}">{v}</td>')
        body.append(f'<tr class="{"h" if i == 0 and header_row else ""}"><th class="rn">{i + 1}</th>{"".join(cells)}</tr>')
    return f'<table class="gs-grid">{head}{"".join(body)}</table>'


SHEETS_MENUS = ["파일", "수정", "보기", "삽입", "서식", "데이터", "도구", "확장 프로그램", "도움말"]


def sheets_window(rows, title="스프레드시트", marks=None, dd_for=None, extra_menus=(), tabs=("시트1",), active=None,
                  tab_marks: dict | None = None, colors=None, overlay="") -> str:
    """구글 시트 화면. extra_menus=('🗂 회원업무',)처럼 스크립트로 만든 메뉴를 메뉴줄 끝에 추가."""
    active = active or tabs[0]
    tab_marks = tab_marks or {}
    tab_html = "".join(f'<span class="{"on" if t == active else ""}">{mk(E(t), tab_marks[t]) if t in tab_marks else E(t)}</span>' for t in tabs)
    return (f'<div class="gs-top"><div class="gs-logo"></div><div class="gs-title">{E(title)} ☆</div></div>'
            f'{menubar(list(SHEETS_MENUS) + list(extra_menus), marks, dd_for)}<div class="gs-bar"></div>'
            f'<div class="gs-fx"><b>fx</b></div>{grid(rows, colors)}<div class="gs-tabs">＋ ≡ {tab_html}</div>{overlay}')


def app_window(title: str, body_html: str, icon_color="#1a73e8", menus=(), marks=None, dd_for=None, overlay="") -> str:
    """범용 앱/웹 화면(캔바·노션·사내 시스템 등). body_html에 grid/버튼/입력칸 등을 자유롭게 구성."""
    mb = menubar(list(menus), marks, dd_for) if menus else ""
    return (f'<div class="win-top"><span class="win-icon" style="background:{icon_color}"></span>'
            f'<span class="win-title">{E(title)}</span></div>{mb}<div class="win-body">{body_html}</div>{overlay}')


def code_editor(code_lines, files=("Code.gs",), active=None, fn="myFunction", marks=None, log=None,
                project="제목 없는 프로젝트", app="Apps Script", files_dd="") -> str:
    """코드 편집기(Apps Script 편집기 모양). marks 키: save, run, fn, add, project, log, file:<이름>"""
    marks = marks or {}
    active = active or files[0]

    def m(key, text):
        return mk(text, marks[key]) if key in marks else text

    def hl(line):
        s = E(line)
        for kw in ("function ", "const ", "return ", "let ", "var "):
            s = s.replace(kw, f'<span class="k">{kw}</span>')
        if "//" in s:
            a, b = s.split("//", 1)
            s = a + f'<span class="c">//{b}</span>'
        return s

    file_items = "".join(f'<div class="f {"on" if f == active else ""}">{m("file:" + f, E(f))}</div>' for f in files)
    lines = "\n".join(f'<span class="ln">{i + 1}</span>{hl(l)}' for i, l in enumerate(code_lines))
    log_html = ""
    if log:
        log_html = '<div class="as-log">' + m("log", '<div class="lh">실행 로그</div>') + "".join(
            f'<div class="row"><span>오후 3:00:0{i}</span><span>{E(a)}</span><span>{E(b)}</span></div>' for i, (a, b) in enumerate(log)) + "</div>"
    return (f'<div class="as-head"><div class="logo"></div><span>{E(app)}</span><span class="pn">{m("project", E(project))}</span></div>'
            f'<div class="as"><div class="as-rail"><span>ⓘ</span><span style="color:#1a73e8">‹›</span><span>⏰</span><span>≡</span><span>⚙</span></div>'
            f'<div class="as-files" style="position:relative"><div class="h"><span>파일</span>{m("add", "<b>＋</b>")}</div>{file_items}{files_dd}</div>'
            f'<div class="as-main"><div class="as-tool"><span>↶ ↷</span>{m("save", "💾")}{m("run", "<span class=run>▷ 실행</span>")}'
            f'<span>디버그</span>{m("fn", f"<span class=sel>{E(fn)} ▾</span>")}<span>실행 로그</span></div>'
            f'<div class="as-code">{lines}</div>{log_html}</div></div>')


def google_auth(kind: str, app_name="제목 없는 프로젝트", email="my.account@example.com") -> str:
    """구글 권한 승인 화면 3종: 'account'(계정 선택) / 'unverified'(확인하지 않은 앱) / 'consent'(권한 체크)"""
    logo = '<div class="glogo"><b>G</b><b>o</b><b>o</b><b>g</b><b>l</b><b>e</b></div>'
    if kind == "account":
        return (f'<div class="gw">{logo}<h4>계정 선택</h4><div style="color:#5f6368">계속하려면 <b>{E(app_name)}</b>(으)로 이동</div>'
                f'<div class="acct">{mk(f"<span class=av>나</span> <span>내 계정<br><small>{E(email)}</small></span>", 1)}</div>'
                f'<div class="acct"><span class="av" style="background:#9aa0a6">+</span> 다른 계정 사용</div></div>')
    if kind == "unverified":
        return (f'<div class="gw">{logo}<div class="warnicon">⚠</div><h4>Google에서 확인하지 않은 앱</h4>'
                f'<p style="color:#5f6368">개발자({E(email)})가 Google에 인증을 요청할 때까지 이 앱을 사용하지 마세요.</p>'
                f'<p style="margin-top:12px">{mk("<span class=lnk>고급</span>", 1)}</p>'
                f'<p style="margin-top:6px">{mk(f"<span class=lnk>{E(app_name)}(으)로 이동(안전하지 않음)</span>", 2)}</p>'
                f'<div class="foot"><span class="gbtn p">안전한 페이지로 돌아가기</span></div></div>')
    if kind == "consent":
        perms = ["Google Sheets 스프레드시트 보기, 수정, 생성, 삭제", "나로서 이메일 보내기"]
        rows = "".join(f'<div class="perm"><span class="cb on"></span><span>{p}</span></div>' for p in perms)
        return (f'<div class="gw">{logo}<h4>{E(app_name)}에서 내 Google 계정에 대한 추가 액세스를 요청합니다</h4>'
                f'<div class="perm">{mk("<span class=cb on></span> <b>모두 선택</b>", 1)}</div>{rows}'
                f'<div class="foot"><span class="gbtn">취소</span>{mk("<span class=gbtn p>계속</span>", 2)}</div></div>')
    raise ValueError(kind)


def mail_view(subject: str, body: str, sender="보낸 사람", to="나", marks=(1, 2)) -> str:
    """받은 메일 화면"""
    return (f'<div class="gm"><div class="subj">{mk(E(subject), marks[0])} <span class="pill b">받은편지함</span></div>'
            f'<div class="from"><span><b>{E(sender)}</b><br><small>받는사람: {E(to)}</small></span></div>'
            f'<div class="body">{mk(E(body), marks[1])}</div></div>')


def chat_view(messages, input_text="메시지를 입력하세요", app="Claude", marks: dict | None = None,
              hello: str = "무엇을 도와드릴까요?") -> str:
    """AI 대화 화면. messages=[('user'|'ai', 텍스트), ...], marks={메시지순번: 번호, 'input': 번호, 'send': 번호}
    messages가 비어 있으면 '새 채팅' 첫 화면(인사말 + 입력창)으로 그린다."""
    marks = marks or {}
    out = [] if messages else [f'<div class="hello"><b>{E(app)}</b>{E(hello)}</div>']
    for i, (who, text) in enumerate(messages):
        m = f'<div class="msg {who}">{E(text)}</div>'
        out.append(mk(m, marks[i]) if i in marks else m)
    inp = f'<span>{E(input_text)}</span>'
    send = '<span class="send">↑</span>'
    inbox = f'<div class="inbox">{mk(inp, marks["input"]) if "input" in marks else inp}{mk(send, marks["send"]) if "send" in marks else send}</div>'
    return f'<div class="win-top"><span class="win-icon" style="background:#c96442"></span><span class="win-title">{E(app)}</span></div><div class="chat">{"".join(out)}{inbox}</div>'


def sidebar(title: str, inner_html: str) -> str:
    """화면 오른쪽에 붙는 작업 패널(overlay로 사용)"""
    return f'<div class="sidebar"><div class="sb-t"><span>{E(title)}</span><span>✕</span></div>{inner_html}</div>'


# ───────────────────────────── 부록 ─────────────────────────────

def shot_list_section() -> str:
    """부록용: 실제 캡처 교체 안내 + 화면 ID 목록(런타임이 자동으로 채움)"""
    return ('<h3>화면 캡처 목록(실제 화면 교체용)</h3><p>아래 화면 ID 이름으로 실제 캡처를 <code>shots/</code> 폴더에 PNG로 저장하면, '
            '교안을 열 때 모형 화면 대신 실제 캡처가 자동으로 보입니다. 실제 개인정보가 보이는 화면은 찍지 마세요.</p><div id="shotlist"></div>')


# ───────────────────────────── 빌드 ─────────────────────────────

@dataclass
class Page:
    pid: str      # 탭 id(영문·숫자)
    num: str      # 탭 번호 배지('' 이면 생략. '1교시', '준비', '부록' 같은 짧은 글도 가능)
    label: str    # 탭 이름
    html: str     # 페이지 본문(hero/wrap 등)
    accent: str = ""     # 색 계열: 'p' 보라 / 'o' 주황 / 'g' 청록 / 't' 회색(부록). 비우면 첫 탭은 홈 색, 나머지는 보라
    nav_title: str = ""  # 하단 이전·다음 버튼에 보일 이름. 비우면 '번호 · 탭 이름'


def _pagenav(pages: list[Page], i: int) -> str:
    def name(p: Page) -> str:
        return p.nav_title or (f"{p.num} · {p.label}" if p.num else p.label)

    def btn(p: Page | None, cls: str, lab: str) -> str:
        if p is None:
            return f'<button class="pnbtn {cls}" type="button" disabled><span class="pnl">{lab}</span><span class="pnt">—</span></button>'
        return (f'<button class="pnbtn {cls}" type="button" data-go="{E(p.pid)}"><span class="pnl">{lab}</span>'
                f'<span class="pnt">{E(name(p))}</span></button>')

    prev = pages[i - 1] if i > 0 else None
    nxt = pages[i + 1] if i + 1 < len(pages) else None
    return f'<div class="pn-wrap"><div class="pagenav">{btn(prev, "prev", "← 이전")}{btn(nxt, "next", "다음 →")}</div></div>'


def _fill_steps(html_: str) -> str:
    """탭 한 장 안의 단계 진행 표시(1 / N, 막대)와 toc() 칩을 채운다."""
    found = re.findall(r'<section class="step" id="s([^"]*)" data-title="([^"]*)"', html_)
    n = len(found)
    for i in range(n):
        html_ = html_.replace("@@CNT@@", f"{i + 1} / {n}", 1).replace("@@PCT@@", f"{(i + 1) / n * 100:.1f}%", 1)
    chips = "".join(f'<a href="#s{no}"><span class="sn">{no}</span>{t}</a>' for no, t in found)
    return html_.replace("@@TOC@@", f'<div class="stepchips">{chips}</div>' if chips else "")


def build(out_path, pages: list[Page], *, title: str, description: str, brand=("AS", "교안", "부제"),
          site_url: str | None = None, og_image: str | None = None, og_title: str | None = None,
          site_name: str | None = None, extra_css: str = "", footer: str | None = None, clay: bool = True) -> Path:
    """index.html 생성. site_url(배포 주소, '/'로 끝)과 og_image(파일명)를 주면 카카오톡·SNS 미리보기 태그를 넣는다.
    extra_css: 이 교안에만 필요한 스타일(새 도구 모형 등) — lesson.css를 고치지 말고 여기로 넘긴다.
    footer: 맨 아래 한 줄(HTML 허용). 비우면 '제목 · 부제'. 출처·가상 브랜드 안내는 <span class="src">…</span>로.
    clay: 점토(클레이) 3D 모션 레이어(assets/clay.css + clay_runtime.js). 기본 켜짐, 차분한 교안이면 clay=False.
    모든 탭 맨 아래에 '← 이전 / 다음 →' 버튼이 탭 순서대로 자동으로 붙는다(첫 탭 이전·마지막 탭 다음은 비활성)."""
    css = (HERE / "lesson.css").read_text(encoding="utf-8")
    clay = clay and (HERE / "clay.css").exists() and (HERE / "clay_runtime.js").exists()  # 파일이 없으면 조용히 건너뜀
    if clay:  # 점토(클레이) 3D 모션: 스쿼시·스트레치 타일, 3D 기울기·시차, 꿀렁이는 구슬, 점토 질감 카드·버튼, 스크롤 등장
        css += "\n" + (HERE / "clay.css").read_text(encoding="utf-8")
    css += ("\n/* 교안 전용 */\n" + extra_css if extra_css else "")
    js = (HERE / "lesson_runtime.js").read_text(encoding="utf-8")
    ids = [p.pid for p in pages]
    js = js.replace("__PAGE_IDS__", ",".join(f'"{i}"' for i in ids))

    def acc(i: int, p: Page) -> str:
        return p.accent or ("home" if i == 0 else "p")

    nav = "".join(f'<button class="tab t-{acc(i, p)}" data-p="{E(p.pid)}">{f"<span class=tnum>{E(p.num)}</span>" if p.num else ""}{E(p.label)}</button>'
                  for i, p in enumerate(pages))
    body = "".join(f'<main class="page acc-{acc(i, p)}" id="{E(p.pid)}"><div class="pg-body">{_fill_steps(p.html)}</div>{_pagenav(pages, i)}</main>'
                   for i, p in enumerate(pages))
    foot = f"<footer>{footer if footer is not None else E(title + ' · ' + brand[2])}</footer>"
    og = ""
    if site_url and og_image:
        t = E(og_title or title)
        og = f"""
<meta property="og:type" content="website">
<meta property="og:site_name" content="{E(site_name or brand[2])}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{E(description)}">
<meta property="og:image" content="{E(site_url + og_image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="{E(site_url)}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{E(description)}">
<meta name="twitter:image" content="{E(site_url + og_image)}">"""
    clay_js = f"<script>{(HERE / 'clay_runtime.js').read_text(encoding='utf-8')}</script>\n" if clay else ""
    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{E(title)}</title>
<meta name="description" content="{E(description)}">{og}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&amp;display=swap">
<style>{css}</style>
</head>
<body>
<nav class="nav"><div class="nav-inner"><div class="brand"><div class="logo">{E(brand[0])}</div><div><div class="bt">{E(brand[1])}</div><div class="bs">{E(brand[2])}</div></div></div><div class="tabs">{nav}</div></div></nav>
{body}
{foot}
<script>{js}</script>
{clay_js}</body>
</html>
"""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    return out
