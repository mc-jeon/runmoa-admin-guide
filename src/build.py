"""런모아 관리자 페이지 · API 키 · AI(MCP) 연결 따라 하기 교안
실행: python src/build.py <출력폴더>  → <출력폴더>/index.html
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import (Page, box, build, cards, chat_view, code_block, course_flow, dialog, downloads, fig, figs, flow, gbtn, hero,
                       howto, kbd, lecture, mk, prompt, quiz, section, shot_list_section, step, table, takeaways, tip, toc, ui, wrap)
from clay import CLAY_CSS, CLAY_JS
from mocks_runmoa import (RA_CSS, SETTING_TABS, browser, btn, card, chk, opt, ra_admin, terminal)

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://mc-jeon.github.io/runmoa-admin-guide/"
PC = "관리자 설정과 AI 연결은 PC에서 하세요. 휴대폰에서는 복습용으로 보고, 그림은 탭하면 크게 볼 수 있습니다."
CRUMB = "설정 › 고급 설정 › API 키"

# ───────────── 자주 쓰는 모형 조각 ─────────────
PUB = card("브라우저용 스토어프론트 키 <span class='ra-badge g'>공개돼도 되는 키</span>",
           '<div class="ra-row"><span class="ra-key">moa_pub_7f3k••••••••</span>' + btn("복사") + "</div>",
           "홈페이지(브라우저)에 넣는 키 · 조회·로그인·장바구니·주문용")


def preset_card(sel="기본 발급", opt_mark=None, make_mark=None):
    items = [("기본 발급", "추가 권한 없음"), ("주문 조회", ""), ("배송 연동", ""), ("배송 및 구매확정", "")]
    inner = "".join(opt(n, on=(n == sel), n=(opt_mark if n == sel else None), note=note) for n, note in items)
    inner += '<div class="ra-row" style="margin-top:6px">' + btn("운영 키 생성", "p", make_mark) + "</div>"
    return card("새 운영 키의 용도", inner, "서버용 비공개 API 키를 새로 만듭니다")


def key_list(extra="", copy_mark=None, domain_mark=None, save_mark=None, del_mark=None, perm_html="", new=True):
    row = ('<div class="ra-row"><b style="font-size:12px">운영 키 #1</b>'
           + ('<span class="ra-badge g">새로 만듦</span>' if new else "")
           + '<span class="ra-key">••••••••••••3a9c</span>' + btn("복사", "", copy_mark) + btn("삭제", "r", del_mark) + "</div>"
           '<div class="ra-row"><span style="font-size:11.5px">허용 도메인</span>'
           + (mk('<span class="ra-in">sulttans-bookcafe.example.com</span>', domain_mark) if domain_mark else '<span class="ra-in">sulttans-bookcafe.example.com</span>')
           + btn("저장", "", save_mark) + "</div>")
    return card("서버용 비공개 API 키 목록 <span class='ra-badge r'>비밀</span>", row + perm_html + extra)


def perm_box(on=(), n_map=None):
    n_map = n_map or {}
    perms = [("주문·멤버십과 구매자 이름·이메일 조회", False), ("배송 수령인 이름·연락처·주소 조회", False),
             ("배송 시작 및 배송완료 처리", False), ("배송 상품 구매확정 (정산 지갑 적립)", False),
             ("주문 취소·반품·교환 승인/거절 및 환불 처리", True), ("배송 상품 구매확정 후 환불", True),
             ("정산 신청", True), ("판매자 인증·서류 및 정산 계좌 등록", False)]
    inner = "".join(chk(p + (" 💸" if money else ""), on=(p in on), n=n_map.get(p), money=money) for p, money in perms)
    return '<div style="border-top:1px dashed #e3e6ee;margin-top:6px;padding-top:5px"><div style="font-size:11.5px;font-weight:700">추가 권한 (선택)</div>' + inner + "</div>"


def admin_api(body, **kw):
    return ra_admin(body, crumb=CRUMB, tabs=SETTING_TABS, tab_on="고급 설정", **kw)


# ───────────── 홈 ─────────────
home = hero("✦ 쑬딴스북카페 운영자용 · 비개발자 실습 교안 · 약 2시간 30분",
            "런모아 관리자,<br><em>보고 따라 하기</em>",
            "API 키 만들기부터 권한 켜기·끄기, Claude Code에 런모아를 연결해 AI에게 운영을 맡기는 법까지 화면 순서대로 따라 합니다.",
            pills=("관리자 메뉴 찾기", "운영 키 만들기", "권한 켜고 끄기", "AI(MCP) 연결", "안전 수칙"),
            art=(("🔑", "API 키"), ("🛡️", "권한"), ("🤖", "AI 연결"), ("🧯", "해제")))
home += wrap(
    box("ok", "먼저 1단계부터 — 메뉴 페이지 관리",
        "이 교안은 <b>2단계</b>입니다. 홈페이지 메뉴 보이기·숨기기·이름·순서·저장하기가 아직 낯설면 "
        '<a href="menu-pages/" target="_blank" rel="noopener"><b>1단계 ‘메뉴 페이지 관리, 천천히 따라 하기’</b></a>를 먼저 보세요.')
    + howto()
    + section("오늘의 흐름", "카드를 누르면 그 탭으로 갑니다", eyebrow="COURSE")
    + course_flow([("🧭", "1 · 20분", "개념 잡기", "키 2가지와<br>AI 연결 이해", "p1"),
                   ("🗺️", "2 · 15분", "화면 찾기", "설정 › 고급 설정<br>› API 키", "p2"),
                   ("🔑", "3 · 25분 ★", "운영 키 만들기", "용도 고르기·복사<br>허용 도메인", "p3"),
                   ("🛡️", "4 · 20분 ★", "권한 켜고 끄기", "필요한 것만<br>돈 권한은 신중히", "p4"),
                   ("🤖", "5 · 30분 ★", "AI 연결", "Claude Code에<br>런모아 연결", "p5"),
                   ("🧑‍💼", "6 · 30분 ★", "AI에게 맡기기", "권한 고르기<br>요청·해제", "p6")])
    + section("오늘 할 수 있게 되는 것")
    + cards([("🗺️", "메뉴 길 찾기", "API 키 화면이 어디 있고 각 칸이 무엇인지 압니다"),
             ("🔑", "운영 키 발급", "용도에 맞는 키를 만들고 안전하게 보관합니다"),
             ("🛡️", "권한 관리", "필요한 권한만 켜고, 다 쓰면 끄거나 삭제합니다"),
             ("🤖", "AI 운영 비서", "Claude Code가 상품·공지·통계를 대신 처리하게 합니다")], cols=4)
    + section("시간표", "★ = 직접 해 보는 핵심 실습")
    + table(["탭", "내용", "시간"], [["1 개념 잡기", "연결 방법 3가지, 키 2가지, 손님 화면이 움직이는 순서", "20분"],
                                   ["2 화면 찾기", "판매자 관리자 › 설정 › 고급 설정 › API 키", "15분"],
                                   ["3 운영 키 만들기 ★", "용도(프리셋) 고르기 → 생성 → 복사·보관 → 허용 도메인", "25분"],
                                   ["4 권한 켜고 끄기 ★", "추가 권한 체크, 돈이 움직이는 권한, 유출 시 삭제", "20분"],
                                   ["5 AI 연결 ★", "Claude Code에 런모아 MCP 등록·로그인·확인", "30분"],
                                   ["6 AI에게 맡기기 ★", "할 일별 권한 → 다시 로그인 → 요청 → 연결 해제", "30분"],
                                   ["부록", "오류 해결, 되돌리기, 용어, 개인정보 체크", "필요할 때"]])
    + lecture("<strong>\"키는 열쇠, 권한은 열쇠로 열 수 있는 방입니다.\"</strong> 필요한 방만 열어 주고, 다 쓰면 거둬들이면 됩니다.",
              "💡 오늘 꼭 기억할 한 문장")
    + box("warn", "세 가지 약속", "① 서버용 비공개 키와 로그인 링크·코드는 <b>채팅·문의 글·카톡에 붙여넣지 않습니다.</b><br>"
          "② 카드 번호·정산 계좌는 <b>AI에게 입력하지 않습니다</b>(결제 동의는 사람이 직접).<br>"
          "③ 정산 신청·환불처럼 <b>돈이 움직이는 권한</b>은 꼭 필요할 때만 켭니다.")
    + section("실습 파일", "강의 중 복사해 쓰는 글과 명령입니다")
    + downloads([("practice/권한_고르기_체크리스트.txt", "📄 권한 고르기 체크리스트", "g"),
                 ("practice/AI_요청틀_모음.txt", "🤖 AI 요청틀 모음", "g"),
                 ("code/01_런모아_MCP_등록.txt", "⌨️ MCP 등록 명령", ""),
                 ("code/02_런모아_로그인.txt", "⌨️ 로그인 명령", ""),
                 ("code/03_권한_바꿔_다시_연결.txt", "⌨️ 권한 바꿔 다시 연결", "")])
    + box("info", "이 교안의 화면 그림", "그림은 런모아 공식 개발자 문서(api-docs.runmoa.ai)에 적힌 메뉴 이름을 바탕으로 그린 <b>모형</b>입니다. "
          "실제 화면은 위치·모양이 조금 다를 수 있으니 메뉴 <b>이름</b>을 기준으로 찾으세요."))

# ───────────── 1. 개념 ─────────────
p1 = hero("1 · 20분", "먼저 그림으로<br><em>개념 잡기</em>", "코드를 몰라도 괜찮습니다. 열쇠 두 개와 AI 출입증 하나만 기억하면 됩니다.",
          pills=("스토어프론트 키", "서버용 비공개 키", "MCP"), art=(("🪧", "간판"), ("🔐", "금고"), ("🪪", "출입증"), ("🛒", "주문")))
p1 += wrap(toc() + step(
    "1-1", "런모아와 연결하는 3가지 길", "누가, 어디서, 무엇으로 런모아에 들어오는지 구분합니다.",
    [("아래 표를 읽고 비유를 기억하기", "간판 · 금고 열쇠 · AI 출입증"),
     ("우리 카페에 필요한 것 동그라미 치기", "대부분은 ‘간판’과 ‘AI 출입증’이면 충분합니다.")], one=True, time="7분",
    extra=table(["", "🪧 스토어프론트 키", "🔐 서버용 비공개 키", "🪪 MCP(AI 연결)"],
                [["비유", "가게 간판 — 누구나 봐도 됨", "금고 열쇠 — 절대 보이면 안 됨", "AI 직원 출입증 — 허락한 방만"],
                 ["생김새", "<code>moa_pub_…</code>", "긴 비밀 문자열", "키 없음, 런모아 계정으로 로그인"],
                 ["쓰는 곳", "홈페이지(브라우저)", "판매자 서버·외부 서비스", "Claude Code · Codex"],
                 ["할 수 있는 일", "상품 보기, 로그인, 장바구니, 주문, 결제 시작", "상품 등록·수정, 정산·환불(켠 경우)", "사이트·페이지·상품·쿠폰·통계 운영"],
                 ["만드는 곳", "관리자 API 키 화면", "설정 › 고급 설정 › API 키", "Claude Code에서 로그인"]], raw=True),
    ok="세 가지를 ‘간판·금고 열쇠·출입증’으로 말할 수 있으면 성공입니다.")
    + step("1-2", "손님 화면은 이렇게 움직입니다", "홈페이지에서 손님이 주문하기까지 런모아가 어떤 순서로 일하는지 압니다.",
           ["아래 흐름을 왼쪽부터 따라 읽기", ("결제 수단 확인", "현재 문서 기준으로 NicePay 카드결제만 지원합니다.")], one=True, time="6분",
           extra=flow([("① 둘러보기", "사이트·상품·콘텐츠 목록"), ("② 로그인", "런모아 로그인 화면으로 갔다 돌아옴"),
                       ("③ 장바구니", "로그인 전에도 담김"), ("④ 주문", "주문서 생성"), ("⑤ 결제", "NicePay 카드결제"),
                       ("⑥ 마이페이지", "주문·구매 콘텐츠·후기")])
           + lecture("홈페이지에 들어가는 건 <b>간판 키(moa_pub)</b>뿐입니다. 손님이 로그인하면 손님 전용 ‘이용권(토큰)’이 따로 생겨서 "
                     "장바구니·주문·마이페이지가 열립니다. 상품을 새로 만들거나 고치는 일은 홈페이지에서 하지 않습니다."),
           ok="‘장바구니는 로그인 전에도, 주문·마이페이지는 로그인 후에’를 설명할 수 있으면 성공입니다.")
    + step("1-3", "우리에게 맞는 길 고르기", "할 일에 따라 어떤 연결을 쓸지 스스로 고릅니다.",
           ["아래 표에서 하고 싶은 일을 찾기", "오른쪽 칸의 탭으로 이동해 실습하기"], one=True, time="7분",
           extra=table(["하고 싶은 일", "쓰는 것", "교안 탭"],
                       [["홈페이지에 상품·장바구니 보이게", "🪧 스토어프론트 키", "2탭(키 위치 확인)"],
                        ["외부 배송·주문 프로그램과 연동", "🔐 서버용 운영 키 + 권한", "3·4탭"],
                        ["AI에게 공지·상품·쿠폰·통계 맡기기", "🪪 MCP(AI 연결)", "5·6탭"]]),
           ok="우리 카페가 오늘 실습할 길을 하나 이상 골랐으면 성공입니다.")
    + quiz([("서버용 비공개 키는 홈페이지(HTML) 안에 넣어도 된다.", "X", "금고 열쇠입니다. 브라우저·HTML·공개 저장소에 두면 안 됩니다."),
            ("AI(MCP) 연결에는 API 키를 입력하지 않고 런모아 계정으로 로그인한다.", "O", "Claude Code에서 런모아 로그인 링크를 열어 동의합니다."),
            ("손님은 로그인하지 않으면 장바구니에 담을 수 없다.", "X", "게스트 장바구니가 있어 로그인 전에도 담깁니다.")])
    + takeaways("1탭에서 가져가는 것", ["간판 키(moa_pub) = 공개 가능, 금고 열쇠(서버용 키) = 비밀", "AI 연결은 키 대신 로그인 + 허락한 권한",
                                    "손님 흐름: 둘러보기 → 로그인 → 장바구니 → 주문 → 결제 → 마이페이지"]))

# ───────────── 2. 화면 찾기 ─────────────
p2 = hero("2 · 15분", "API 키 화면<br><em>찾아가기</em>", "판매자 관리자에서 설정 › 고급 설정 › API 키까지 길을 익힙니다.",
          pills=("판매자 관리자", "설정", "고급 설정", "API 키"), art=(("🏠", "관리자"), ("⚙️", "설정"), ("🧰", "고급"), ("🔑", "API 키")))
P2_STEPS = [step(
    "2-1", "판매자 관리자 열고 설정 누르기", "API 키가 있는 ‘설정’ 메뉴로 들어갑니다.",
    [("런모아에 로그인한 뒤 판매자 관리자 열기", "사이트 관리자 권한이 있는 계정이어야 합니다."),
     f"왼쪽 메뉴 맨 아래 {ui('설정')} 클릭"], time="4분",
    ok="화면 위쪽에 ‘기본 설정 · 결제 · 도메인 · 고급 설정’ 같은 작은 탭이 보이면 성공입니다.",
    stuck="설정 메뉴가 보이지 않으면 사이트 ‘관리자’ 계정이 아닐 수 있습니다. 사이트 소유자에게 관리자 권한을 요청하세요.",
    figure=fig("m2-01", "판매자 관리자 › 설정", ra_admin(
        card("오늘의 요약", '<div class="ra-row"><span class="ra-badge">주문 3건</span><span class="ra-badge g">방문 128명</span></div>')
        + card("공지", '<div style="font-size:11.5px">12월 독서모임 신청 접수 중</div>'),
        nav_on="홈", nav_marks={"설정": 2}, crumb="홈"))),
step(
    "2-2", "고급 설정 › API 키로 이동", "키를 만들고 관리하는 화면을 엽니다.",
    [f"위쪽 작은 탭에서 {ui('고급 설정')} 클릭", f"아래로 내려 {ui('API 키')} 항목 찾기"], time="4분",
    ok="‘새 운영 키의 용도’와 ‘서버용 비공개 API 키 목록’이 보이면 성공입니다.",
    stuck="탭 이름이 조금 다르면 ‘고급’ 또는 ‘개발자’가 들어간 메뉴를 찾아보세요.",
    figure=fig("m2-02", "설정 › 고급 설정 › API 키", ra_admin(
        mk('<div class="ra-h">API 키</div>', 2, block=True) + PUB + preset_card() + key_list(new=False),
        crumb=CRUMB, tabs=SETTING_TABS, tab_on="고급 설정", tab_marks={"고급 설정": 1}))),
step(
    "2-3", "화면 세 구역 읽기", "API 키 화면의 세 칸이 각각 무엇인지 압니다.",
    ["① 브라우저용 스토어프론트 키 — 홈페이지에 넣는 공개 키", "② 새 운영 키의 용도 — 서버용 키를 새로 만드는 곳",
     "③ 서버용 비공개 API 키 목록 — 만든 키, 허용 도메인, 추가 권한, 삭제"], one=True, time="7분",
    extra=box("info", "브라우저용 키 위치", "문서에는 브라우저용 키(<code>moa_pub_…</code>)와 서버용 키를 구분하라고 되어 있습니다. "
              "그림처럼 같은 API 키 화면에 함께 있는지는 실제 화면에서 확인하세요.")
    + tip("y", "이 화면은 <b>사이트 관리자만</b> 바꿀 수 있고, 권한을 바꾸면 관리자 활동 기록에 남습니다."),
    ok="세 구역 이름을 보고 각각 ‘간판·만들기·금고 목록’이라고 말할 수 있으면 성공입니다."),
quiz([("API 키는 ‘설정 › 고급 설정’ 안에 있다.", "O", "판매자 관리자 › 설정 › 고급 설정 › API 키입니다."),
            ("권한을 바꾸면 기록이 남지 않는다.", "X", "관리자 활동 기록에 남습니다.")]),
takeaways("2탭에서 가져가는 것", ["길: 설정 › 고급 설정 › API 키", "세 구역: 공개 키 / 새 운영 키 / 비공개 키 목록"])]
p2 += wrap(toc() + "".join(P2_STEPS))

# ───────────── 3. 운영 키 만들기 ─────────────
p3 = hero("3 · 25분", "운영 키<br><em>만들고 보관하기</em>", "용도를 고르고, 키를 만들고, 안전한 곳에 보관하고, 허용 도메인을 저장합니다.",
          pills=("용도 프리셋", "운영 키 생성", "복사·보관", "허용 도메인"), art=(("🎛️", "용도"), ("🔑", "생성"), ("🗄️", "보관"), ("🌐", "도메인")))
p3 += wrap(toc() + step(
    "3-1", "용도(프리셋) 고르기", "이 키로 할 일에 꼭 맞는 묶음을 고릅니다.",
    [("아래 표에서 할 일에 맞는 용도 찾기", "모르면 ‘기본 발급’이 가장 안전합니다."),
     f"{ui('새 운영 키의 용도')}에서 그 항목 선택"], time="7분",
    extra=table(["용도", "새 키에 함께 켜지는 권한", "이럴 때"],
                [["기본 발급", "추가 권한 없음", "상품·콘텐츠 등록·수정 연동"],
                 ["주문 조회", "주문·멤버십, 구매자 이름·이메일 조회", "주문 현황을 외부 프로그램에서 볼 때"],
                 ["배송 연동", "주문 조회 + 배송 시작·배송완료", "택배·배송 프로그램 연동"],
                 ["배송 및 구매확정", "배송 연동 + 구매확정", "배송 끝나면 자동 구매확정까지"]])
    + tip("p", "프리셋은 <b>새로 만드는 키에만</b> 적용됩니다. 이미 있는 키와 테스트 키는 바뀌지 않습니다."),
    ok="원하는 용도 앞 동그라미가 파랗게 채워지면 성공입니다.",
    figure=fig("m3-01", "새 운영 키의 용도 선택", admin_api(preset_card(sel="주문 조회", opt_mark=2)))) + step(
    "3-2", "운영 키 생성하고 복사·보관", "키를 만들고, 받을 사람에게 안전하게 전달합니다.",
    [f"{ui('운영 키 생성')} 클릭", f"목록에 생긴 키 옆 {ui('복사')} 클릭",
     ("비밀번호 관리자 등 안전한 곳에 붙여넣어 보관", "카톡·이메일 본문·채팅·문의 글에 붙여넣지 않습니다.")], time="8분",
    ok="‘서버용 비공개 API 키 목록’에 새 키 한 줄이 생기면 성공입니다.",
    stuck="버튼이 눌리지 않으면 용도를 먼저 골랐는지 확인하세요.",
    figure=figs(fig("m3-02", "운영 키 생성", admin_api(preset_card(sel="주문 조회", make_mark=1))),
                fig("m3-03", "새로 생긴 키 복사", admin_api(key_list(copy_mark=2)))),
    extra=box("no", "이렇게 하면 안 돼요", "서버용 키를 홈페이지 HTML·자바스크립트에 넣기 / 깃허브 같은 공개 저장소에 올리기 / AI 채팅창에 붙여넣기")) + step(
    "3-3", "허용 도메인 저장", "이 키를 쓸 우리 서비스 주소를 등록합니다(권한 저장 전에 필요).",
    [f"키 아래 {ui('허용 도메인')} 칸에 우리 서비스 주소 입력", f"{ui('저장')} 클릭"], time="5분",
    extra=tip("y", "허용 도메인이 저장되지 않은 예전 키는 <b>허용 도메인을 먼저 저장해야</b> 추가 권한을 저장할 수 있습니다."),
    ok="저장 후 다시 열어도 주소가 그대로 남아 있으면 성공입니다.",
    stuck="주소는 개발자·연동 업체에게 받은 그대로 입력하세요(https:// 포함 여부도 확인).",
    figure=fig("m3-04", "허용 도메인 입력·저장", admin_api(key_list(domain_mark=1, save_mark=2)))) + step(
    "3-4", "키가 새었을 때: 삭제 후 새로 만들기", "유출이 의심되면 바로 막습니다.",
    [f"새어 나간 키 옆 {ui('삭제')} 클릭", f"확인 창에서 {ui('삭제')} 클릭", "3-1부터 다시 해서 새 키 만들기", "새 키를 연동 업체에 다시 전달"],
    time="5분",
    ok="목록에서 예전 키가 사라지고, 새 키로 연동이 다시 되면 성공입니다.",
    stuck="삭제하면 그 키를 쓰던 연동은 바로 멈춥니다. 연동 업체에 미리 알려 주세요.",
    figure=figs(fig("m3-05", "키 삭제", admin_api(key_list(del_mark=1, new=False))),
                fig("m3-06", "삭제 확인 창", admin_api(key_list(new=False), overlay=dialog(
                    "이 키를 삭제할까요?", "삭제하면 이 키를 쓰는 연동이 바로 멈춥니다.", gbtn("취소") + gbtn("삭제", True, 2))))))
    + quiz([("모르면 ‘기본 발급’을 고르는 것이 가장 안전하다.", "O", "추가 권한이 없는 키입니다. 필요한 권한은 나중에 켤 수 있습니다."),
             ("키가 새었으면 비밀번호만 바꾸면 된다.", "X", "키를 삭제하고 새로 만들어야 합니다.")])
    + takeaways(
    "3탭에서 가져가는 것", ["용도 고르기 → 운영 키 생성 → 복사·보관", "허용 도메인 먼저 저장", "새었으면 삭제 후 재발급"]), pc_note=PC)

# ───────────── 4. 권한 ─────────────
p4 = hero("4 · 20분", "필요한 권한만<br><em>켜고 끄기</em>", "키마다 추가 권한을 체크합니다. 돈이 움직이는 권한은 기본이 꺼짐입니다.",
          pills=("추가 권한 (선택)", "확인 창", "💸 돈 권한", "403 오류"), art=(("☑️", "체크"), ("💸", "돈 권한"), ("🔒", "서버만"), ("🧾", "기록")))
p4 += wrap(toc() + step(
    "4-1", "권한 이름 쉬운 말로 읽기", "체크 상자 하나하나가 무엇을 열어 주는지 압니다.",
    ["아래 표에서 각 권한이 하는 일 읽기", "💸 표시 = 실제 돈이 움직이는 권한"], one=True, time="6분",
    extra=table(["관리자 화면 이름", "쉬운 말", "주의"],
                [["주문·멤버십과 구매자 이름·이메일 조회", "주문 목록·회원 명단 보기", "고객정보가 외부로 전달됨"],
                 ["배송 수령인 이름·연락처·주소 조회", "택배 받을 사람 정보 보기", "개인정보 · 주문 조회도 필요"],
                 ["배송 시작 및 배송완료 처리", "배송 상태 바꾸기", ""],
                 ["배송 상품 구매확정 (정산 지갑 적립)", "구매확정 처리", ""],
                 ["주문 취소·반품·교환 승인/거절 및 환불 처리 💸", "환불까지 처리", "돈이 나감"],
                 ["배송 상품 구매확정 후 환불 💸", "확정 뒤 환불", "돈이 나감"],
                 ["정산 신청 💸", "정산 신청하기", "돈이 움직임"],
                 ["판매자 인증·서류 및 정산 계좌 등록", "판매자 인증·계좌 등록", "정산 신청과는 별개"]])
    + tip("p", "권한은 서로 따로입니다. ‘정산 신청’만 켠 키로는 환불을 못 하고, ‘환불’만 켠 키로는 정산 신청을 못 합니다."),
    ok="💸 표시 권한 세 가지를 말할 수 있으면 성공입니다.") + step(
    "4-2", "주문 조회 권한 켜기(연습)", "가장 흔한 ‘주문 조회’ 권한을 켜 봅니다.",
    [f"키 아래 {ui('추가 권한 (선택)')}에서 {ui('주문·멤버십과 구매자 이름·이메일 조회')} 체크",
     f"확인 창 내용을 읽고 {ui('확인')} 클릭"], time="6분",
    ok="체크 상자가 파랗게 채워진 채로 남아 있으면 성공입니다.",
    stuck="저장이 안 되면 3-3 허용 도메인을 먼저 저장하세요.",
    figure=figs(fig("m4-01", "추가 권한 체크", admin_api(key_list(new=False, perm_html=perm_box(
        on=("주문·멤버십과 구매자 이름·이메일 조회",), n_map={"주문·멤버십과 구매자 이름·이메일 조회": 1})))),
        fig("m4-02", "권한 켜기 확인 창", admin_api(key_list(new=False), overlay=dialog(
            "추가 권한을 켤까요?", "구매자 이름·이메일이 이 키를 받은 외부 서비스로 전달됩니다. 필요한 경우에만 켜세요.",
            gbtn("취소") + gbtn("확인", True, 2)))))) + step(
    "4-3", "돈 권한은 시험 → 확인 → 실제 순서로", "환불·정산 권한을 켜야 할 때 사고 없이 진행합니다.",
    [("정말 필요한지, 누가 쓰는지 먼저 적기", "실습 파일 ‘권한 고르기 체크리스트’ 사용"),
     ("필요한 키 하나에만 켜기", "기존 키·새 키 모두 기본값은 꺼짐입니다."),
     ("작업이 끝나면 다시 끄기", "켜 둘 이유가 없으면 끕니다.")], one=True, time="4분",
    extra=box("no", "AI·외부 서비스에 맡길 때", "이 권한이 켜진 키나 연결은 별도 승인 화면 없이 실제 환불·정산이 실행될 수 있습니다.")
    + lecture("권한이 꺼져 있어도 <b>정산 요약, 정산 신청 내역, 구매확정 대기, 취소·반품·교환 요청 목록은 볼 수 있습니다.</b> "
              "‘보기’만 필요하면 돈 권한은 켜지 않아도 됩니다."),
    ok="체크리스트에 ‘누가·왜·언제 끌지’를 적었으면 성공입니다.") + step(
    "4-4", "이런 메시지가 오면", "권한 관련 오류를 보고 원인을 압니다.",
    ["연동 업체가 알려 준 오류 문구를 아래 표에서 찾기", "해결 칸대로 조치하기"], one=True, time="4분",
    extra=table(["오류 문구", "뜻", "해결"],
                [["403 API_KEY_PERMISSION_REQUIRED", "그 키에 필요한 권한이 꺼져 있음", "4-2처럼 해당 권한 켜기"],
                 ["403 SERVER_ONLY", "서버 전용 기능을 브라우저(홈페이지)에서 부름", "개발자에게 ‘서버에서 호출’하도록 요청"],
                 ["키 도메인 확인 오류(403)", "허용 도메인이 아닌 곳에서 부름", "3-3 허용 도메인 확인"]]),
    ok="오류 문구만 보고 ‘권한 문제 / 위치 문제 / 도메인 문제’를 구분하면 성공입니다.")
    + quiz([("요청 글에 scope라고 적으면 권한이 생긴다.", "X", "권한은 관리자 화면에서 켜야만 생깁니다."),
            ("돈이 움직이는 권한은 기본값이 꺼짐이다.", "O", "기존 키와 새 키 모두 기본값은 꺼져 있습니다.")])
    + takeaways("4탭에서 가져가는 것", ["추가 권한은 키마다 따로, 필요한 것만", "💸 환불·정산 권한은 쓰고 나면 끄기",
                                    "403 API_KEY_PERMISSION_REQUIRED = 권한 꺼짐"]))

# ───────────── 5. AI 연결 ─────────────
ADD_CMD = (ROOT / "code/01_런모아_MCP_등록.txt")
LOGIN_CMD = (ROOT / "code/02_런모아_로그인.txt")
p5 = hero("5 · 30분", "Claude Code에<br><em>런모아 연결하기</em>", "명령 두 줄을 붙여넣고, 런모아 로그인 링크를 직접 열어 동의하면 끝입니다.",
          pills=("MCP", "명령 복사", "로그인 링크", "동의", "연결 확인"), art=(("⌨️", "등록"), ("🔗", "링크"), ("✅", "동의"), ("💬", "확인")))
p5 += wrap(toc() + step(
    "5-1", "터미널 열고 Claude Code 확인", "명령을 붙여넣을 창을 열고 Claude Code가 설치됐는지 봅니다.",
    [("터미널 열기", "Windows: 시작 → ‘PowerShell’ 검색 / Mac: Spotlight → ‘터미널’"),
     "아래 명령을 복사해 붙여넣고 Enter", "버전 숫자가 나오는지 보기"], time="5분",
    extra=code_block("Claude Code 확인", text="claude --version\n", cid="c-ver"),
    ok="‘2.x.x (Claude Code)’처럼 버전이 나오면 성공입니다.",
    stuck="‘claude’를 찾을 수 없다고 나오면 Claude Code를 먼저 설치하세요(claude.com/claude-code 안내).",
    figure=fig("m5-01", "버전 확인", terminal(['<span class="pr">PS C:\\Users\\cafe&gt;</span> ' + mk("claude --version", 2),
                                             mk('<span class="ok">2.1.0 (Claude Code)</span>', 3)]))) + step(
    "5-2", "런모아 MCP 등록 명령 붙여넣기", "Claude Code에 ‘런모아’라는 연결을 추가합니다.",
    [f"아래 상자의 {ui('📋 전체 복사')} 클릭", "터미널에 붙여넣고 Enter", "‘Added … runmoa’ 문구 확인"], time="7분",
    extra=code_block("런모아 MCP 등록 (공식 문서 명령)", path=ADD_CMD, cid="c-add", download_href="code/01_런모아_MCP_등록.txt", wrap=True)
    + box("info", "Windows PowerShell에서 오류가 나면", "따옴표가 많은 명령이라 오래된 PowerShell(5.x)에서는 오류가 날 수 있습니다. "
          "그럴 땐 <b>Claude Code 대화창</b>에 ‘아래 명령을 그대로 실행해줘’라고 쓰고 명령을 붙여넣으세요. 또는 Git Bash·PowerShell 7에서 실행하세요."),
    ok="‘Added http MCP server runmoa to user config’ 문구가 나오면 성공입니다.",
    stuck="‘already exists’가 나오면 이미 등록된 것입니다. 5-3으로 넘어가세요.",
    figure=fig("m5-02", "등록 명령 실행", terminal(['<span class="pr">PS C:\\Users\\cafe&gt;</span> ' + mk("claude mcp add-json --scope user runmoa '{…}'", 2),
                                                 mk('<span class="ok">Added http MCP server runmoa to user config</span>', 3)]))) + step(
    "5-3", "로그인 링크를 직접 열어 동의하기", "내 런모아 계정으로 AI 연결을 허락합니다.",
    ["아래 로그인 명령 복사 → 터미널에 붙여넣고 Enter", ("터미널에 나온 긴 링크를 복사해 크롬 주소창에 붙여넣기", "AI에게 브라우저 조작을 맡기지 말고 직접 엽니다."),
     "런모아 계정으로 로그인", ("요청 권한과 앱 이름(runmoa-claude-code)을 확인하고 동의", "다른 앱 이름이 보이면 멈추세요."),
     ("터미널이 주소를 붙여넣으라고 하면, 이동된 주소창 주소 전체를 복사해 붙여넣기", "이 주소·코드는 누구에게도 보내지 않습니다.")], time="10분",
    extra=code_block("런모아 로그인", path=LOGIN_CMD, cid="c-login", download_href="code/02_런모아_로그인.txt"),
    ok="터미널에 인증 성공 문구가 나오고, 다음 단계 질문에 AI가 계정 정보를 답하면 성공입니다.",
    stuck="리디렉션 URI 오류: 명령을 다시 복사(clientId·포트 18232가 정확해야 함). 429 오류: 화면에 나온 시간만큼 기다린 뒤 처음 링크를 다시 열고 로그인 버튼은 한 번만.",
    figure=figs(fig("m5-03", "로그인 링크 출력", terminal([
        '<span class="pr">PS C:\\Users\\cafe&gt;</span> ' + mk("claude mcp login runmoa --no-browser", 1),
        '<span class="dim">Open this URL in your browser:</span>',
        mk('<span class="url">https://api.runmoa.com/oauth/authorize?client_id=runmoa-claude-code&amp;…</span>', 2),
        '<span class="warn">Paste the redirect URL here:</span> ' + mk("▌", 5)])),
        fig("m5-04", "런모아 로그인·동의 화면(예시)", browser("api.runmoa.com/…", (
            '<div class="consent"><h5>Claude Code 연결을 허락할까요?</h5>'
            '<div class="app">앱: <b>runmoa-claude-code</b></div>'
            + mk('<div style="font-size:11.5px">요청 권한<ul><li>계정 정보 보기 (account:read)</li><li>새 사이트 만들기 (sites:create)</li></ul></div>', 4, block=True)
            + '<div class="btns">' + btn("취소") + btn("동의", "p") + '</div></div>'), url_mark=None)))) + step(
    "5-4", "연결 확인 질문하기", "AI가 런모아 계정을 실제로 볼 수 있는지 확인합니다.",
    [("터미널에서 claude 입력 후 Enter로 Claude Code 열기", "이미 열려 있다면 그 창에서 해도 됩니다."),
     "아래 확인 질문 복사 → 붙여넣기 → 보내기", "AI 답에 내 계정·사이트 이름이 나오는지 보기"], time="8분",
    extra=prompt("Runmoa MCP로 연결된 내 계정을 확인하고, 운영 중인 사이트 목록을 알려줘. 브라우저를 자동 조작하지 말고 로그인·승인 링크가 필요하면 링크만 알려줘.",
                 label="확인 질문", tag="Claude Code", try_title="✍️ 바로 해 보기")
    + lecture("도구 목록은 Claude Code가 스스로 받아옵니다. 직접 입력할 것은 없습니다. 도구가 안 보이면 Claude Code를 껐다 켜 보세요."),
    ok="AI가 계정 정보(runmoa_get_account)와 사이트 목록을 답하면 성공입니다.",
    stuck="‘runmoa 도구가 없다’고 하면 Claude Code 안에서 /mcp 를 입력해 runmoa 상태를 보고, 인증이 필요하면 거기서 인증을 누르세요.",
    figure=fig("m5-05", "연결 확인", chat_view([("user", "Runmoa MCP로 연결된 내 계정을 확인하고, 운영 중인 사이트 목록을 알려줘."),
                                             ("ai", "연결된 계정: cafe-owner@… / 운영 중인 사이트: 쑬딴스북카페(실습) 1곳입니다. 기존 사이트를 편집하려면 사이트 운영 권한으로 다시 연결해야 해요.")],
                                            app="Claude Code", marks={0: 2, 1: 3})))
    + quiz([("로그인 링크는 AI에게 열어 달라고 맡긴다.", "X", "링크는 사람이 직접 엽니다. 주소·코드는 공유하지 않습니다."),
            ("처음 연결 권한(account:read sites:create)만으로는 기존 사이트를 고칠 수 없다.", "O", "기존 사이트 운영은 6탭처럼 권한을 바꿔 다시 로그인합니다.")])
    + takeaways("5탭에서 가져가는 것", ["명령 2줄: 등록(add-json) → 로그인(login)", "링크는 직접 열고, 앱 이름 runmoa-claude-code 확인",
                                    "확인 질문으로 연결 테스트"]), pc_note=PC)

# ───────────── 6. AI에게 맡기기 ─────────────
p6 = hero("6 · 30분", "AI에게<br><em>카페 운영 맡기기</em>", "할 일에 맞는 권한을 골라 다시 로그인하고, 요청하고, 다 쓰면 연결을 해제합니다.",
          pills=("권한 고르기", "다시 로그인", "사이트 선택", "요청틀", "연결 해제"), art=(("🧩", "권한"), ("🔁", "재로그인"), ("📝", "요청"), ("🧯", "해제")))
p6 += wrap(toc() + step(
    "6-1", "할 일에 맞는 권한 고르기", "AI에게 맡길 일에 필요한 최소 권한만 고릅니다.",
    ["아래 표에서 맡길 일 찾기", "오른쪽 권한 글자를 체크리스트에 옮겨 적기"], one=True, time="6분",
    extra=table(["맡길 일", "필요한 권한(scope)"],
                [["새 사이트 만들기", "account:read sites:create (처음 연결 기본값)"],
                 ["페이지 보기·고치기", "platform:read pages:read pages:write"],
                 ["상품·VOD 보기·고치기", "platform:read catalog:read catalog:edit"],
                 ["상품 새로 등록·이미지 올리기", "platform:read catalog:read catalog:write media:write"],
                 ["공지·FAQ 게시판", "platform:read boards:manage"],
                 ["쿠폰 관리", "platform:read coupons:write"],
                 ["팝업 관리", "platform:read popups:write"],
                 ["판매 분석 / 유입 통계", "platform:read sales:read / platform:read analytics:read"],
                 ["주문 목록·상세", "platform:read orders:read"],
                 ["정산 조회", "platform:read settlement:read"]])
    + tip("r", "💸 <b>settlement:request · orders:adjust · orders:refund_confirmed</b>는 실제 정산·환불이 승인 화면 없이 실행될 수 있습니다. 꼭 필요한 사이트에만."),
    ok="오늘 실습할 권한 묶음(예: 페이지·상품·공지)을 한 줄로 적었으면 성공입니다.") + step(
    "6-2", "권한을 바꿔 다시 연결하기", "고른 권한으로 연결을 새로 만들고 다시 로그인합니다.",
    [("아래 명령 3줄을 복사", "예시는 ‘페이지·상품 수정·공지 게시판’ 권한입니다."),
     ("둘째 줄의 scopes 글자를 6-1에서 고른 권한으로 바꾸기", "권한 사이는 띄어쓰기 한 칸"),
     ("터미널에 한 줄씩 붙여넣고 Enter", "셋째 줄을 넣으면 로그인 링크가 나옵니다. 링크는 직접 크롬에서 엽니다."),
     ("런모아에서 운영할 사이트를 직접 선택", "새로 만든 사이트도 따로 동의가 필요합니다."), f"{ui('동의')} 클릭"], time="8분",
    extra=code_block("권한 바꿔 다시 연결", path=ROOT / "code/03_권한_바꿔_다시_연결.txt", cid="c-rescope",
                     download_href="code/03_권한_바꿔_다시_연결.txt", wrap=True)
    + box("warn", "설정만 바꾸면 안 돼요", "권한을 추가하려면 <b>반드시 다시 로그인해서 동의</b>해야 합니다. 토큰이 저절로 갱신되는 것만으로는 권한이 늘지 않습니다."),
    ok="다시 확인 질문(5-4)을 했을 때 AI가 사이트 연결(connection)을 찾으면 성공입니다.",
    stuck="도구가 일부만 보이면 동의한 권한을 확인하세요. ‘계정 연결’과 ‘사이트 연결’은 다릅니다.",
    figure=fig("m6-01", "사이트 선택·권한 동의(예시)", browser("api.runmoa.com/…", (
        '<div class="consent"><h5>사이트 운영 권한 동의</h5><div class="app">앱: <b>runmoa-claude-code</b></div>'
        + mk('<div class="ra-opt on"><i></i><span>쑬딴스북카페(실습)</span></div>', 4, block=True)
        + '<div style="font-size:11.5px">요청 권한<ul><li>페이지 보기·편집</li><li>상품 보기·수정</li><li>공지·FAQ 게시판 관리</li></ul></div>'
        + '<div class="btns">' + btn("취소") + mk(btn("동의", "p"), 5) + "</div></div>")))) + step(
    "6-3", "AI에게 운영 요청하기", "요청틀의 [ ]만 바꿔 실제 일을 맡깁니다.",
    [("먼저 ‘조회만’ 요청으로 시험하기", "아무것도 바꾸지 말라고 덧붙입니다."),
     ("바꾸는 일은 ‘초안 먼저 보여줘’ 요청하기", "내가 ‘좋아’라고 할 때만 실행"),
     "결과를 관리자 화면에서 직접 확인"], time="10분",
    extra=prompt("Runmoa MCP로 [쑬딴스북카페] 사이트의 상품 목록을 보여줘. 이름, 가격, 판매 상태만 표로 정리하고 아무것도 수정하지 마.",
                 label="요청틀 1 · 조회만", tag="Claude Code")
    + prompt("Runmoa MCP로 [쑬딴스북카페] 사이트 공지 게시판에 아래 공지를 올리려고 해. 먼저 올릴 내용을 보여주고, 내가 \"좋아\"라고 하면 그때 올려줘.\n- 제목: [12월 독서모임 안내]\n- 내용: [12. 19.(토) 오후 3시, 카페 2층에서 진행합니다.]",
             label="요청틀 2 · 공지 올리기", tag="Claude Code", file_name="요청틀_공지.txt", try_title="✍️ 바로 해 보기")
    + prompt("Runmoa MCP로 [쑬딴스북카페] 사이트의 [이번 달] 판매 분석과 유입 통계를 요약해줘. 숫자는 표로, 눈에 띄는 점은 3줄로.",
             label="요청틀 3 · 통계 요약", tag="Claude Code")
    + cards([("✅", "AI에게 줘도 되는 것", "사이트 이름, 공지 문구, 상품 이름·가격, 원하는 결과 모양"),
             ("⛔", "주면 안 되는 것", "카드 번호, 정산·환불 계좌, 서버용 비공개 키, 로그인 링크·코드"),
             ("💡", "요령", "조회 → 초안 → 확인 → 실행 순서. 삭제는 소유자가 review_url에서 따로 승인")], cols=3),
    ok="AI가 표나 초안을 보여 주고, 관리자 화면에서 같은 내용이 확인되면 성공입니다.",
    stuck="‘권한이 없다’고 하면 요청틀 모음 5번(권한이 모자랄 때)을 보내 필요한 권한을 물어보고 6-2를 다시 하세요.",
    figure=fig("m6-02", "공지 초안 확인 후 실행", chat_view([
        ("user", "…공지를 올리려고 해. 먼저 올릴 내용을 보여주고, 내가 \"좋아\"라고 하면 그때 올려줘."),
        ("ai", "초안입니다. 제목: 12월 독서모임 안내 / 내용: 12. 19.(토) 오후 3시, 카페 2층… 이대로 올릴까요?"),
        ("user", "좋아")], app="Claude Code", marks={0: 1, 2: 2}))) + step(
    "6-4", "다 쓰면 연결 해제", "AI가 더 이상 사이트에 접근하지 못하게 거둬들입니다.",
    [("크롬에서 연결 관리 페이지 열기", "https://api.runmoa.com/mcp/connections"),
     f"해제할 연결 옆 {ui('연결 해제')} 클릭", ("내 컴퓨터 로그인 정보도 지우기", "터미널: claude mcp logout runmoa")], time="6분",
    extra=code_block("내 컴퓨터 로그인 정보 지우기", text="claude mcp logout runmoa\n", cid="c-logout")
    + tip("y", "컴퓨터에서 로그아웃만 해서는 동의가 철회되지 않습니다. <b>연결 관리 페이지에서 해제</b>까지 해야 합니다."),
    ok="연결 관리 페이지 목록에서 해당 연결이 사라지면 성공입니다.",
    figure=fig("m6-03", "연결 관리 페이지(예시)", browser("api.runmoa.com/mcp/connections", (
        '<div class="ra-h">연결된 AI 앱</div>'
        + card("runmoa-claude-code · 쑬딴스북카페(실습)", '<div class="ra-row"><span class="ra-badge">페이지</span><span class="ra-badge">상품</span><span class="ra-badge">게시판</span>'
               + btn("연결 해제", "r", 2) + "</div>", "동의한 날: 12. 15.")), url_mark=1)))
    + quiz([("권한을 추가하려면 다시 로그인해서 동의해야 한다.", "O", "설정만 바꾸거나 토큰 갱신만으로는 권한이 늘지 않습니다."),
            ("터미널에서 로그아웃하면 런모아 쪽 동의도 자동으로 사라진다.", "X", "연결 관리 페이지에서 해제해야 합니다.")])
    + takeaways("6탭에서 가져가는 것", ["맡길 일 → 최소 권한 → 다시 로그인·사이트 동의", "조회 → 초안 → 확인 → 실행",
                                    "다 쓰면 연결 관리 페이지에서 해제"]), pc_note=PC)

# ───────────── 부록 ─────────────
ap = hero("부록", "막혔을 때<br><em>해결 노트</em>", "자주 보는 오류, 되돌리기, 용어, 개인정보 체크, 실제 캡처 교체 방법입니다.",
          pills=("오류표", "되돌리기", "용어", "개인정보")) + wrap(
    section("자주 보는 오류", "문구를 찾아 해결 칸대로 하세요")
    + table(["문구·증상", "원인", "해결"], [
        ["403 API_KEY_PERMISSION_REQUIRED", "키에 필요한 추가 권한이 꺼짐", "4-2처럼 권한 켜기"],
        ["403 SERVER_ONLY", "서버 전용 기능을 홈페이지에서 호출", "개발자에게 서버에서 호출하도록 요청"],
        ["권한 저장이 안 됨", "예전 키에 허용 도메인이 없음", "3-3 허용 도메인 먼저 저장"],
        ["리디렉션 URI 오류", "clientId·콜백 주소·포트 불일치", "등록 명령을 다시 복사(runmoa-claude-code, 18232)"],
        ["429 로그인 요청 과다", "로그인을 여러 번 누름", "표시된 시간만큼 기다린 뒤 처음 링크 다시 열기, 버튼은 한 번만"],
        ["로그인 화면에 다른 앱 이름", "다른 앱의 로그인 링크를 씀", "Claude Code는 runmoa-claude-code여야 함"],
        ["도구가 일부만 보임", "동의한 권한 부족, 계정·사이트 연결 혼동", "6-1 권한 확인 후 6-2 다시 연결"],
        ["권한 추가했는데 안 됨", "다시 로그인·동의를 안 함", "6-2 다시 로그인하고 사이트 동의"],
        ["주소를 브라우저로 열면 405", "정상(MCP는 웹페이지가 아님)", "Claude Code에서 연결 확인"],
        ["로컬 콜백 접속 실패", "18232 포트를 다른 프로그램이 사용 / 로그인 명령이 종료됨", "다른 프로그램 종료 후 로그인 명령 다시 실행"],
        ["홈페이지 403 USER_SITE_MISMATCH", "다른 사이트의 손님 로그인 정보", "손님에게 로그아웃 후 다시 로그인 안내"]])
    + section("되돌리기")
    + table(["한 일", "되돌리는 법"], [["운영 키 만들기", "목록에서 삭제"], ["추가 권한 켜기", "체크 해제"],
                                     ["AI 연결(MCP 등록)", "연결 관리 페이지에서 해제 + claude mcp logout runmoa + claude mcp remove runmoa --scope user"],
                                     ["AI가 올린 공지·상품 수정", "관리자 화면에서 직접 수정·숨김(삭제는 소유자 승인)"]])
    + section("용어 풀이")
    + table(["용어", "쉬운 말"], [["API", "프로그램끼리 주고받는 창구"], ["API 키", "창구를 쓰는 열쇠"],
                                 ["스토어프론트", "손님이 보는 홈페이지(가게 앞)"], ["MCP", "AI가 런모아 기능을 쓰게 해 주는 연결 규칙"],
                                 ["scope(스코프)", "AI에게 허락한 일의 범위"], ["토큰", "로그인하면 생기는 임시 이용권"],
                                 ["허용 도메인", "이 키를 써도 되는 인터넷 주소"], ["터미널", "글자로 명령을 넣는 검은 창"]])
    + section("개인정보·보안 체크리스트")
    + table(["확인", "내용"], [["☐", "서버용 키를 HTML·카톡·채팅·문의 글·공개 저장소에 두지 않았다"],
                              ["☐", "구매자 정보 권한(주문 조회·수령인)은 필요한 키·연결에만 켰다"],
                              ["☐", "💸 정산·환불 권한은 쓰고 나서 껐다"],
                              ["☐", "카드 번호·정산 계좌를 AI에게 입력하지 않았다"],
                              ["☐", "로그인 링크·코드·이동된 주소를 남에게 보내지 않았다"],
                              ["☐", "다 쓴 AI 연결은 연결 관리 페이지에서 해제했다"],
                              ["☐", "캡처할 때 실제 고객 정보·계정 메일이 보이지 않게 가렸다"]])
    + section("참고 문서", "런모아 공식 개발자 문서")
    + table(["문서", "주소"], [["문서 홈", "https://api-docs.runmoa.ai/"], ["API 키 종류", "https://api-docs.runmoa.ai/start/api-keys/"],
                             ["빠른 시작", "https://api-docs.runmoa.ai/start/quickstart/"],
                             ["AI 스토어프론트 빌드", "https://api-docs.runmoa.ai/reference/ai-storefront-build/"],
                             ["Claude Code·Codex 연결", "https://api-docs.runmoa.ai/mcp/connect/"]])
    + shot_list_section())

pages = [Page("home", "개요", "과정 안내", home),
         Page("p1", "1", "개념 잡기", p1, accent="p", nav_title="1 · 개념 잡기"),
         Page("p2", "2", "화면 찾기", p2, accent="g", nav_title="2 · API 키 화면 찾기"),
         Page("p3", "3", "운영 키", p3, accent="o", nav_title="3 · 운영 키 만들기"),
         Page("p4", "4", "권한", p4, accent="o", nav_title="4 · 권한 켜고 끄기"),
         Page("p5", "5", "AI 연결", p5, accent="o", nav_title="5 · Claude Code 연결"),
         Page("p6", "6", "AI에게 맡기기", p6, accent="o", nav_title="6 · AI에게 운영 맡기기"),
         Page("ap", "부록", "해결 노트", ap, accent="t")]

build(OUT / "index.html", pages,
      title="런모아 관리자 따라 하기 · API 키와 AI 연결",
      description="비개발자도 화면 보고 따라 하는 런모아 관리자 교안 — 운영 키 만들기, 권한 켜고 끄기, Claude Code에 런모아 MCP 연결까지",
      brand=("RM", "런모아 관리자 따라 하기", "쑬딴스북카페 운영자 실습"),
      site_url=SITE_URL, og_image="og_image.jpg", extra_css=RA_CSS + CLAY_CSS,
      footer='런모아 관리자 따라 하기 교안 · 2026. 12. 기준<span class="src">출처: 런모아 개발자 문서(api-docs.runmoa.ai) · 화면 그림은 문서의 메뉴 이름을 바탕으로 만든 모형이며, 쑬딴스북카페(실습)·키 값은 모두 가상입니다.</span>')
print("wrote", OUT / "index.html")

# CLAUDE.md 규칙: twitter:description 태그 추가
_idx = OUT / "index.html"
_h = _idx.read_text(encoding="utf-8")
if 'name="twitter:description"' not in _h:
    import html as _html
    _d = _html.escape("비개발자도 화면 보고 따라 하는 런모아 관리자 교안 — 운영 키 만들기, 권한 켜고 끄기, Claude Code에 런모아 MCP 연결까지")
    _h = _h.replace('<meta name="twitter:image"', f'<meta name="twitter:description" content="{_d}">\n<meta name="twitter:image"', 1)
    _idx.write_text(_h, encoding="utf-8")

# 점토 3D 모션 스크립트(본문 끝)
_h = _idx.read_text(encoding="utf-8")
if "점토 3D 모션" not in _h:
    _h = _h.replace("</body>", CLAY_JS + "</body>", 1)
    _idx.write_text(_h, encoding="utf-8")
