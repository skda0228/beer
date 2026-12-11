# 통합 계보도(beer-genealogy.html) 안의 n번째 <svg>를 단독 SVG 파일로 뽑는다.
#   python3 mkig.py beer-genealogy.html 일본_맥주_계보_인포그래픽.svg 0
#   python3 mkig.py beer-genealogy.html 한국_맥주_계보_인포그래픽.svg 1
# 통합본의 SVG 글자 규칙은 섹션(.s-jp / .s-kr) 아래에 걸려 있으므로,
# 그 섹션 클래스를 <svg> 뿌리에 붙여 단독 파일에서도 같은 규칙이 먹게 한다.
import re, sys
src, out = sys.argv[1], sys.argv[2]
nth = int(sys.argv[3]) if len(sys.argv) > 3 else 0
html = open(src, encoding='utf-8').read()
style = re.search(r'<style>.*?</style>', html, re.S).group(0)
m = list(re.finditer(r'<svg\b.*?</svg>', html, re.S))[nth]
svg = m.group(0)
sec = re.findall(r'<section class="([^"]+)"', html[:m.start()])
cls = sec[-1].split()[0] if sec else ''
i = svg.index('>')
head = svg[:i]
# viewBox on the <svg> element itself — not on any nested <marker>
x, y, w, h = re.search(r'viewBox="(-?[\d.]+) (-?[\d.]+) ([\d.]+) ([\d.]+)"', head).groups()
head = head.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s"%s' % (w, h, ' class="%s"' % cls if cls else ''), 1)
bg = '<rect x="%s" y="%s" width="%s" height="%s" fill="var(--panel)"/>' % (x, y, w, h)
open(out, 'w', encoding='utf-8').write(head + '>' + style + bg + svg[i+1:])
print(out, w, h, cls)
