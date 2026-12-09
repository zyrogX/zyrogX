# Embeds subset copies of Schibsted Grotesk and JetBrains Mono (both SIL Open Font License) into each SVG,
# so GitHub shows the real type. Reads src/*.svg, writes img/*.svg. Needs: pip install fonttools brotli
# The fonts are fetched once from the google/fonts repository into fonts/ and then reused.
import base64, glob, io, os, re, urllib.request
from fontTools import subset
from fontTools.ttLib import TTFont

FONTS = {
    'SG': ('SchibstedGrotesk.ttf', 'https://github.com/google/fonts/raw/main/ofl/schibstedgrotesk/SchibstedGrotesk%5Bwght%5D.ttf'),
    'JB': ('JetBrainsMono.ttf', 'https://github.com/google/fonts/raw/main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf'),
}
os.makedirs('fonts', exist_ok=True)
os.makedirs('img', exist_ok=True)

def font_path(name):
    file, url = FONTS[name]
    path = os.path.join('fonts', file)
    if not os.path.exists(path):
        urllib.request.urlretrieve(url, path)
    return path

def face(name, text):
    f = TTFont(font_path(name))
    s = subset.Subsetter(subset.Options(layout_features=['kern']))
    s.populate(text=text)
    s.subset(f)
    b = io.BytesIO()
    f.flavor = 'woff2'
    f.save(b)
    data = base64.b64encode(b.getvalue()).decode()
    return "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:400 900}" % (name, data)

for src in sorted(glob.glob('src/*.svg')):
    svg = open(src, encoding='utf-8').read()
    body = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    text = ''.join(re.findall(r'>([^<>]+)<', body)) + ' '
    text = text.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"')
    used = [n for n in FONTS if f"'{n}'" in svg]
    svg = svg.replace('/*FONTS*/', ''.join(face(n, text) for n in used))
    out = 'img/' + os.path.basename(src)
    open(out, 'w', encoding='utf-8').write(svg)
    print(out, round(len(svg) / 1024), 'KB')
