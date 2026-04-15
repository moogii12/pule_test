import re

with open(r'c:\puletest\anno_extract.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

sections = []
current_screen = ''
current_items = []

for line in lines:
    line = line.rstrip('\n')
    if line.startswith('=== '):
        if current_screen and current_items:
            sections.append((current_screen, current_items))
        current_screen = line.strip('= ')
        current_items = []
    elif line.startswith('  '):
        current_items.append(line.strip())

if current_screen and current_items:
    sections.append((current_screen, current_items))

screen_map = {
    '즐겨찾기 삭제팝업': '마이페이지 홈',
    'U_MY_INFO-1': '회원정보',
    'U_MY_EVENT-2': '스탬프쿠폰/이벤트',
    'U_RSD-7': '예약내역',
    'U_RSV_RVDONE': '리뷰관리',
    'U_NRDT_PAYDT-1': '예약하기 (매장상세 진입)',
    'U_AREA_PAYDT-4': '결제 화면 (지역별 진입)',
    'U_NRDT_PAYDT-4': '결제 화면 (매장상세 진입)',
    'U_AREA_PC-2': '쿠폰 선택 모달',
    'U_AREA_PC-1': '카드 등록 모달',
    'U_MAIN_OUT(DT)-2': '사진리뷰 상세',
    '계정없을경우 모달': '(기존 정책서에 포함)',
    'U_LOC(PC)': '위치설정(PC)',
    'U_NRDT-6': '내주변 매장 상세',
    'U_AREADTRV': '지역별 매장 리뷰 탭',
    'U_SIGNUP-3': 'SNS 회원가입',
    'U_SIGNUP': '이메일 회원가입',
}

already_in = {'(기존 정책서에 포함)'}

md = []
md.append('\n\n---\n')
md.append('# 추가 화면 정책서 (후반부)\n')
md.append('> Figma Section 1 어노테이션 추가 추출분\n\n')

for screen, items in sections:
    name = screen_map.get(screen, screen)
    if name in already_in:
        continue
    md.append(f'## {name}\n')
    md.append(f'**화면 ID:** {screen}\n\n')

    i = 0
    while i < len(items):
        text = items[i]
        # Check if this is a title (starts with number pattern or specific keywords)
        is_title = bool(re.match(r'^(\d+[-.]|[가-힣]+ \d|리뷰 수정|리뷰 유도|사장님 답변)', text))
        if is_title:
            md.append(f'### {text}\n')
        elif text.startswith('개요') or text.startswith('정책') or text.startswith('구성') or text.startswith('인터랙션'):
            # Format the content with line breaks at key points
            formatted = text
            formatted = formatted.replace(' 인터랙션 ', '\n- **인터랙션:** ')
            formatted = formatted.replace(' 정책 ', '\n- **정책:** ')
            formatted = formatted.replace(' 비고 ', '\n- **비고:** ')
            formatted = formatted.replace(' 정책 · 로직 ', '\n- **정책:** ')
            if formatted.startswith('개요 '):
                formatted = '- **개요:** ' + formatted[3:]
            elif formatted.startswith('정책 '):
                formatted = '- **정책:** ' + formatted[3:]
            elif formatted.startswith('구성 '):
                formatted = '- **구성:** ' + formatted[3:]
            elif formatted.startswith('인터랙션 '):
                formatted = '- **인터랙션:** ' + formatted[5:]
            md.append(f'{formatted}\n\n')
        else:
            md.append(f'- {text}\n\n')
        i += 1
    md.append('---\n\n')

with open(r'c:\puletest\정책서_추가.md', 'w', encoding='utf-8') as f:
    f.writelines(md)

print(f'Generated 정책서_추가.md with {len(sections)} sections')
