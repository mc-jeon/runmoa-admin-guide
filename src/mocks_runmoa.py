"""런모아 관리자·터미널·로그인 동의 화면 모형 (공식 문서의 메뉴 이름을 기준으로 단순화한 모형).
build(..., extra_css=RA_CSS) 필요."""
from html import escape as E

from lessonkit import mk

RA_CSS = """
.ra-top{display:flex;align-items:center;gap:10px;padding:8px 12px;background:#14161f;color:#fff}
.ra-top .lg{font-weight:900;letter-spacing:-.3px}.ra-top .lg b{color:#7cf0c5}
.ra-top .site{margin-left:auto;font-size:11.5px;background:#2a2e3d;padding:3px 9px;border-radius:12px}
.ra{display:flex;min-height:250px}
.ra-side{width:104px;flex:none;background:#f5f6fa;border-right:1px solid #e3e6ee;padding:8px 0}
.ra-side div{padding:6px 12px;color:#444;font-size:12px}
.ra-side div.on{background:#e7ecff;color:#3047d9;font-weight:700;border-left:3px solid #3047d9;padding-left:9px}
.ra-main{flex:1;padding:10px 12px;min-width:0}
.ra-crumb{font-size:11px;color:#8a90a0;margin-bottom:6px}
.ra-tabs{display:flex;gap:4px;border-bottom:1px solid #e3e6ee;margin-bottom:8px}
.ra-tabs span{padding:5px 9px;font-size:12px;color:#666}
.ra-tabs span.on{color:#3047d9;font-weight:700;border-bottom:2px solid #3047d9}
.ra-h{font-weight:800;font-size:13.5px;margin:4px 0 6px}
.ra-card{border:1px solid #e3e6ee;border-radius:8px;padding:8px 10px;margin-bottom:8px;background:#fff}
.ra-card .t{font-weight:700;font-size:12.5px;margin-bottom:5px}
.ra-card .s{font-size:11px;color:#7a8090;margin-bottom:5px}
.ra-key{font-family:Consolas,monospace;font-size:11.5px;background:#f3f4f8;border-radius:4px;padding:3px 7px;display:inline-block}
.ra-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:3px 0}
.ra-btn{display:inline-block;padding:4px 11px;border-radius:6px;border:1px solid #c9cfdd;background:#fff;font-size:11.5px}
.ra-btn.p{background:#3047d9;border-color:#3047d9;color:#fff;font-weight:700}
.ra-btn.r{color:#d93025;border-color:#f0b4ae}
.ra-opt{display:flex;align-items:center;gap:6px;font-size:12px;margin:3px 0}
.ra-opt i{width:13px;height:13px;border:1.5px solid #9aa0ae;border-radius:50%;display:inline-block;flex:none}
.ra-opt.on i{border:4px solid #3047d9}
.ra-chk{display:flex;align-items:flex-start;gap:6px;font-size:11.5px;margin:3px 0}
.ra-chk i{width:13px;height:13px;border:1.5px solid #9aa0ae;border-radius:3px;display:inline-block;flex:none;margin-top:1px;font-style:normal;font-size:10px;line-height:11px;text-align:center;color:#fff}
.ra-chk.on i{background:#3047d9;border-color:#3047d9}
.ra-chk.money{color:#b3261e}
.ra-badge{font-size:10.5px;padding:1px 7px;border-radius:10px;background:#eef1ff;color:#3047d9}
.ra-badge.g{background:#e6f6ee;color:#137333}.ra-badge.r{background:#fde8e6;color:#b3261e}
.ra-in{display:inline-block;border:1px solid #c9cfdd;border-radius:6px;padding:3px 8px;font-size:11.5px;color:#444;min-width:170px}
.term{background:#1e1f24;color:#d7dae0;font-family:Consolas,'Malgun Gothic',monospace;font-size:12px;padding:10px 12px;min-height:200px;line-height:1.7}
.term .mk{display:inline-block;padding:0 16px 0 3px;margin:3px 0}
.term .pr{color:#7cf0c5}.term .dim{color:#8b909c}.term .ok{color:#8ae68a}.term .warn{color:#f5c26b}.term .url{color:#7fb6ff;text-decoration:underline}
.term-top{display:flex;gap:6px;align-items:center;padding:6px 10px;background:#2b2d33;color:#c8ccd4;font-size:11.5px}
.term-top i{width:10px;height:10px;border-radius:50%;display:inline-block}
.br-bar{display:flex;align-items:center;gap:8px;padding:6px 10px;background:#f1f3f4;border-bottom:1px solid #dadce0}
.br-url{flex:1;background:#fff;border-radius:14px;padding:3px 12px;font-size:11.5px;color:#444}
.consent{max-width:360px;margin:12px auto;border:1px solid #e3e6ee;border-radius:12px;padding:14px 16px;text-align:left}
.consent h5{font-size:14px;margin:0 0 6px}
.consent .app{font-size:11.5px;background:#f3f4f8;border-radius:6px;padding:4px 8px;margin:6px 0}
.consent ul{margin:4px 0 8px 16px;padding:0;font-size:11.5px}
.consent .btns{display:flex;justify-content:flex-end;gap:6px;margin-top:8px}
"""

NAV = ("홈", "상품", "콘텐츠", "주문", "회원", "마케팅", "통계", "정산", "설정")
SITE = "쑬딴스북카페(실습)"


def ra_admin(body: str, nav_on: str = "설정", nav_marks: dict | None = None, crumb: str = "",
             tabs=None, tab_on: str = "", tab_marks: dict | None = None, overlay: str = "") -> str:
    """런모아 판매자 관리자 화면. nav_marks={'설정':1}, tabs=('기본 설정',...,'고급 설정'), tab_marks={'고급 설정':2}"""
    nav_marks, tab_marks = nav_marks or {}, tab_marks or {}

    def nv(n):
        t = E(n)
        return f'<div class="{"on" if n == nav_on else ""}">{mk(t, nav_marks[n]) if n in nav_marks else t}</div>'

    tab_html = ""
    if tabs:
        tab_html = '<div class="ra-tabs">' + "".join(
            f'<span class="{"on" if t == tab_on else ""}">{mk(E(t), tab_marks[t]) if t in tab_marks else E(t)}</span>' for t in tabs) + "</div>"
    cr = f'<div class="ra-crumb">{E(crumb)}</div>' if crumb else ""
    return (f'<div class="ra-top"><span class="lg">run<b>moa</b> 판매자 관리자</span><span class="site">🏠 {E(SITE)}</span></div>'
            f'<div class="ra"><div class="ra-side">{"".join(nv(n) for n in NAV)}</div>'
            f'<div class="ra-main">{cr}{tab_html}{body}</div></div>{overlay}')


SETTING_TABS = ("기본 설정", "결제", "도메인", "고급 설정")


def card(title: str, inner: str, sub: str = "") -> str:
    s = f'<div class="s">{sub}</div>' if sub else ""
    return f'<div class="ra-card"><div class="t">{title}</div>{s}{inner}</div>'


def btn(label: str, kind: str = "", n=None) -> str:
    b = f'<span class="ra-btn {kind}">{E(label)}</span>'
    return mk(b, n) if n else b


def opt(label: str, on=False, n=None, note: str = "") -> str:
    nt = f' <span class="ra-badge">{E(note)}</span>' if note else ""
    o = f'<div class="ra-opt{" on" if on else ""}"><i></i><span>{E(label)}{nt}</span></div>'
    return mk(o, n, block=True) if n else o


def chk(label: str, on=False, n=None, money=False) -> str:
    cls = "ra-chk" + (" on" if on else "") + (" money" if money else "")
    c = f'<div class="{cls}"><i>{"✓" if on else ""}</i><span>{E(label)}</span></div>'
    return mk(c, n, block=True) if n else c


def terminal(lines_html: list[str], title: str = "터미널 (Windows PowerShell · Mac 터미널)") -> str:
    """검은 터미널 창. lines_html 항목은 HTML(이스케이프는 호출자)."""
    return (f'<div class="term-top"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i>'
            f'<span style="margin-left:6px">{E(title)}</span></div><div class="term">{"<br>".join(lines_html)}</div>')


def browser(url: str, body: str, url_mark=None) -> str:
    u = f'<span class="br-url">🔒 {E(url)}</span>'
    if url_mark:
        u = f'<span class="br-url">{mk("🔒 " + E(url), url_mark)}</span>'
    return f'<div class="br-bar"><span>◀ ▶ ⟳</span>{u}</div><div style="padding:6px 10px">{body}</div>'
