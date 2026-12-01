#!/usr/bin/env python3
"""統括AI（先輩）の朝刊ページを作る。news/data/*.json（1週1ファイル）から
news/index.html（最新週＋過去の週の一覧）と news/<週の開始日>/index.html を生成する。"""
import json, glob, os, html, re, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEWS = os.path.join(ROOT, 'news')
CSS_V = '20261101g'
FONT_CSS = 'https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&family=JetBrains+Mono:wght@400;600&display=swap'
E = html.escape


def TB(t):
    """題名：長いときは「。」「！」「？」の後で改行する（12/1 松村さん「タイトルが長い場合は改行」）"""
    h = E(t)
    if len(t) <= 24: return h
    return re.sub(r'([。！？])(?=.)', r'\1<br>', h)

def og_image(url):
    """記事ページの og:image（SNSで共有したときに出るサムネイル）のURLを取る。取れなければ空。"""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        t = urllib.request.urlopen(req, timeout=15).read(400000).decode('utf-8', 'ignore')
    except Exception:
        return ''
    for pat in (r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image', r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)'):
        m = re.search(pat, t, re.I)
        if m:
            u = html.unescape(m.group(1))
            if u.startswith('//'): u = 'https:' + u
            return u if u.startswith('http') else ''
    return ''

def fill_images(d, path):
    """（使っていない）以前は記事の og:image を取りに行っていた。11/5 から外部の画像は表示しない
    （他社の画像をそのまま使わない・表示を軽くする）ため、呼び出しをやめた。"""
    changed = False
    for it in d['items']:
        if 'image' not in it:
            it['image'] = og_image(it['url']); changed = True
        for r in it.get('reaction_sources') or []:
            if 'image' not in r:
                r['image'] = og_image(r['url']); changed = True
    if changed:
        json.dump({k: v for k, v in d.items() if k != 'slug'}, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def head(title, desc, url, depth, og='https://takmat21.github.io/assets/ogp.png'):
    up = '../' * depth
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}｜ZAZOU Lab</title>
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
<link rel="canonical" href="https://takmat21.github.io/{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}｜ZAZOU Lab">
<meta property="og:site_name" content="ZAZOU Lab">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="https://takmat21.github.io/{url}">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="description" content="{E(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="{FONT_CSS}" onload="this.onload=null;this.rel='stylesheet'"><noscript><link href="{FONT_CSS}" rel="stylesheet"></noscript>
<link rel="stylesheet" href="{up}assets/style.css?v={CSS_V}">
<style>
.news-item{{border-top:1px solid var(--line);padding:20px 0}}
.news-item h3{{font-size:17px;line-height:1.6;margin:6px 0 8px}}
.news-item p{{margin:0 0 8px;font-size:15px}}
.news-item .imp{{color:var(--sub);font-size:14px;border-left:3px solid var(--accent);padding-left:10px}}
.news-meta{{font-family:var(--mono);font-size:12px;color:var(--faint)}}
.news-meta a{{color:var(--faint)}}
.links{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;margin:12px 0 4px}}
.lk{{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:6px;overflow:hidden;text-decoration:none;color:inherit;background:var(--bg)}}
.lk:hover{{border-color:var(--accent)}}
.lk img{{width:100%;height:auto;aspect-ratio:1.91/1;object-fit:cover;display:block;background:var(--soft)}}
.lk .ph{{width:100%;aspect-ratio:1.91/1;background:var(--soft);display:flex;align-items:center;justify-content:center;font-family:var(--mono);font-size:12px;color:var(--faint)}}
.lk span{{padding:8px 10px;font-size:13px;line-height:1.5}}
.lk small{{display:block;color:var(--faint);font-size:12px}}
.lk small.credit{{margin-top:4px;font-size:11px}}
.week-list{{list-style:none;padding:0;margin:0;border-top:1px solid var(--line)}}
.week-list li{{border-bottom:1px solid var(--line);padding:10px 0}}
.lk.row b{{display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden;font-weight:500;font-size:13.5px;line-height:1.55}}
.rows{{grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:14px}}
@media (max-width:1100px){{.rows{{grid-template-columns:repeat(3,minmax(0,1fr))!important}}}}
@media (max-width:700px){{.rows{{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:10px}}.lk.row span{{padding:7px 8px}}.lk.row b{{font-size:12.5px}}}}
.lk.top{{max-width:760px}}
.lk.top b{{display:block;font-size:19px;line-height:1.55;margin:4px 0 8px}}
.lk.top .go{{display:inline-block;margin-top:10px;color:var(--accent);font-size:13px;font-weight:700}}
.lk.top span{{padding:14px 16px}}
.home .cols>.links,.home .cols>details,.home .cols>.note,.home .cols>.week-list{{margin-top:0}}
.home .cols>.note{{margin-bottom:12px}}
.jump{{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0}}
.jump a{{font-size:13px;border:1px solid var(--line);border-radius:999px;padding:5px 14px;text-decoration:none;color:inherit}}
.jump a:hover{{border-color:var(--accent)}}
details.more{{margin-top:10px}}
details.more>summary{{cursor:pointer;font-size:13px;color:var(--accent);padding:10px 0;font-weight:700}}
section[id]{{scroll-margin-top:16px}}
.news-hero{{display:block;margin:24px 0 0}}
.news-hero img{{display:block;width:100%;height:auto;border-radius:8px}}
@media (max-width:640px){{.tabs{{-webkit-mask-image:linear-gradient(to right,transparent 0,#000 28px,#000 calc(100% - 28px),transparent);mask-image:linear-gradient(to right,transparent 0,#000 28px,#000 calc(100% - 28px),transparent);padding-left:12px;padding-right:12px}}}}
</style></head>
<body{' class="home"' if depth == 1 else ''}><div class="wrap">
<nav class="tabs" aria-label="ページの切り替え"><a href="{up}#about">プロフィール</a><a href="{up}#samples">仕事一覧</a><a href="{up}#system">仕組み</a><a href="{up}#security">安全の決まり</a><a href="{up}#paper">論文</a><a href="{up}#video">動画</a><a href="{up}#tools">道具</a><a href="{up}news/" class="on" aria-current="page">朝刊</a></nav>
'''

def body(d):
    out = [f'<p class="lead">{E(d["lead"])}</p>']
    for it in d['items']:
        parts = [f'<article class="news-item"><span class="tag">{E(it["category"])}</span>', f'<h3>{E(it["title"])}</h3>']
        if it.get('announcement'):
            parts.append(f'<p><strong>発表・発言：</strong>{E(it["announcement"])}</p>')
        if it.get('reaction'):
            parts.append(f'<p><strong>反応：</strong>{E(it["reaction"])}</p>')
        if it.get('summary'):
            parts.append(f'<p>{E(it["summary"])}</p>')
        parts.append(f'<p class="imp">{E(it["implication"])}</p>')
        links = [{'source': it['source'], 'url': it['url'], 'image': it.get('image', ''), 'note': '公式・一次情報'}] + list(it.get('reaction_sources') or [])
        cards = []
        for r in links:
            img = f'<div class="ph">{E(r["source"])}</div>'  # 外部の画像は表示しない（11/5）
            cards.append(f'<a class="lk" href="{E(r["url"])}" target="_blank" rel="noopener">{img}<span>{E(r["source"])}<small>{E(r.get("note",""))}</small></span></a>')
        parts.append('<div class="links">' + ''.join(cards) + '</div>')
        parts.append(f'<div class="news-meta">{E(it["date"])}</div></article>')
        out.append('\n'.join(parts))
    return '\n'.join(out)

NOTE = '<p class="note" style="margin-top:28px">要約は元の記事を読んだうえで統括AI（先輩）が書いたもので、内容の正確さは各出典をご確認ください。記事の権利は各出典に帰属します。</p>'
TAB_JS = ('<script>(function(){var n=document.querySelector(".tabs"),a=n&&n.querySelector(".on");'
          'if(a&&n.scrollWidth>n.clientWidth)n.scrollLeft=Math.max(0,a.offsetLeft-n.offsetLeft-16);})();</script>')
FOOT = '<footer>© 松村貴士 / ZAZOU株式会社</footer>\n</div>' + TAB_JS + '</body></html>\n'


def check_photo(url):
    """og:image が「写真として使えるか」を調べる。ロゴ・小さい画像・極端な形は使わない。
    画像は大きさを調べるためだけに読み、保存しない（自サイトにコピーしない。11/6 松村さん）。"""
    if not url or re.search(r'(^|[/_.-])(logo|favicon|icon|placeholder)([/_.-]|$)', url.split('?')[0], re.I) or url.lower().split('?')[0].endswith('.svg'):
        return False, 0, 0
    try:
        import io
        from PIL import Image
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=20).read(8_000_000)
        im = Image.open(io.BytesIO(data))
        w, h = im.size
        # ロゴらしさ：縮小して色を粗くまとめ、色の種類が少ない・一色が大半を占める画像は写真ではない
        small = im.convert("RGB").resize((64, 34)).quantize(colors=64)
        hist = sorted(small.histogram()[:64], reverse=True)
        flat = hist[0] / (64 * 34)
        kinds = sum(1 for c in hist if c > 4)
    except Exception:
        return False, 0, 0
    is_logo = flat > 0.45 or kinds < 12
    return (w >= 400 and h >= 200 and 1.2 <= w / h <= 2.6 and not is_logo), w, h


def photo_of(a, path):
    """出典（links の1本目）の og:image を、使えるときだけ返す。結果は JSON に残し、次回からは調べない。"""
    l0 = (a.get('links') or [None])[0]
    if not l0:
        return ''
    changed = False
    if 'image' not in l0:
        l0['image'] = og_image(l0['url']); changed = True
    if 'image_ok' not in l0:
        ok, w, h = check_photo(l0.get('image', ''))
        l0['image_ok'], l0['image_size'] = ok, [w, h]; changed = True
    if changed:
        json.dump({k: v for k, v in a.items() if k not in ('slug', 'thumb', 'photo')}, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return l0['image'] if l0.get('image_ok') else ''


def bg_credit(a, link=False):
    """自前の見出し画像に入れた写真の出どころ（撮影者・ライセンス・変更点）。"""
    b = a.get('bg')
    if not b or a.get('photo'):
        return ''
    who = '' if b.get('creator', '不明') == '不明' else E(b['creator']) + '／'
    t = f'写真：{who}{E(b.get("license", ""))}（{E(b.get("change", ""))}）'
    if link:
        return f'<p class="note" style="margin-top:10px">見出し画像の{t}／<a href="{E(b.get("page", ""))}" target="_blank" rel="noopener">元の写真</a>' + (f'／<a href="{E(b["license_url"])}" target="_blank" rel="noopener">ライセンス</a>' if b.get('license_url') else '') + '</p>'
    return f'<small class="credit">{t}</small>'


def photo_img(src, fallback):
    """出典元の写真を元の URL のまま表示。読めなかったときは自前の見出し画像に切り替える。"""
    # 読めないときは自前の見出し画像に替え、「画像：出典元」の表記も消す
    fb = (f' onerror="this.onerror=null;this.src=\'{E(fallback)}\';var c=this.closest(\'.lk\').querySelector(\'.credit\');if(c)c.remove()"'
          if fallback else '')
    return f'<img src="{E(src)}" alt="" loading="lazy" width="600" height="314" referrerpolicy="no-referrer"{fb}>'


def make_thumb(a, p):
    """写真のない号の見出し画像 thumb.png を作る（題名・カテゴリ・日付が変わったときだけ作り直す）。"""
    import hashlib, subprocess
    bg = os.path.join(p, 'bg.jpg') if a.get('bg') and os.path.exists(os.path.join(p, 'bg.jpg')) else ''  # 自由に使える写真（tools/news_photo.py）
    key = hashlib.sha1('|'.join([a.get('category', ''), a['title'], a.get('date', a['slug'][:10])] + ([a['bg'].get('page', ''), 'p1'] if bg else [])).encode()).hexdigest()
    png, stamp = os.path.join(p, 'thumb.png'), os.path.join(p, 'thumb.key')
    if not (os.path.exists(png) and os.path.exists(stamp) and open(stamp).read() == key):
        js = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'news_thumb.js')
        subprocess.run(['node', js, png, a.get('category', '今日の話題'), a['title'], a.get('date', a['slug'][:10])] + ([bg] if bg else []), check=True)
        open(stamp, 'w').write(key)
    webp = os.path.join(p, 'thumb.webp')
    if not os.path.exists(webp) or os.path.getmtime(webp) < os.path.getmtime(png):
        try:
            from PIL import Image
            Image.open(png).convert('RGB').resize((600, 314), Image.LANCZOS).save(webp, 'WEBP', quality=82, method=6)
        except Exception:
            pass  # Pillow が無い環境では PNG をそのまま使う
    a['thumb'] = 'thumb.webp' if os.path.exists(webp) else 'thumb.png'


def build_daily():
    """毎日の記事：news/daily/YYYY-MM-DD.json → news/d/YYYY-MM-DD/index.html。新しい順の一覧を返す。"""
    arts = []
    for f in glob.glob(os.path.join(NEWS, 'daily', '*.json')):
        a = json.load(open(f, encoding='utf-8'))
        a['slug'] = os.path.splitext(os.path.basename(f))[0]
        arts.append(a)
        p = os.path.join(NEWS, 'd', a['slug']); os.makedirs(p, exist_ok=True)
        make_thumb(a, p)  # 自前の見出し画像（写真が使えないときの代わり・自ページの og:image 用）
        a['photo'] = photo_of(a, f)  # 出典の写真（11/6 松村さん「転用できるものは転用する」）
        s = head(a['title'], a['lead'][:110], f'news/d/{a["slug"]}/', 3, f'https://takmat21.github.io/news/d/{a["slug"]}/thumb.png')
        s += f'<header class="hero"><p class="name"><a href="../../">統括AI（先輩）の朝刊</a></p><span class="tag">{E(a.get("category","今日の話題"))}</span><h1>{TB(a["title"])}</h1><p class="news-meta">{E(a.get("date",a["slug"][:10]))}　発行：ZAZOU株式会社</p></header>\n<section class="news-item"><p class="lead">{E(a["lead"])}</p>'
        for sec in a.get('sections', []):
            # 「要約」などの見出しは出さない（12/1 松村さん「要約とか書くな」）。前の号の「自社のAIチーム…」の節だけ見出しを残す
            hd = sec.get('heading', '')
            s += (f'<h3>{E(hd)}</h3>' if hd.startswith('自社のAIチーム') else '') + ''.join(f'<p>{E(x)}</p>' for x in sec['paragraphs'])
        # 出典（11/3 松村さん：URLと、どこの研究チーム・発行元かを必ず載せる）
        s += '<h3>出典</h3><ul class="sources" style="padding-left:1.2em">'
        for l in a.get('links', []):
            bits = [f'<b>{E(l["source"])}</b>']
            if l.get('title'): bits.append(f'「{E(l["title"])}」')
            if l.get('org'): bits.append(E(l['org']))
            if l.get('published'): bits.append(E(l['published']))
            bits.append(f'<a href="{E(l["url"])}" target="_blank" rel="noopener" style="word-break:break-all">{E(l["url"])}</a>')
            s += '<li style="margin:6px 0">' + '／'.join(bits) + '</li>'
        s += '</ul>'
        s += '<h3>関連記事</h3><div class="links">'
        for l in a.get('links', []):
            first = l is a['links'][0]
            credit = ''
            if first and a.get('photo'):
                img = photo_img(a['photo'], a.get('thumb', ''))
                credit = f'<small class="credit">画像：{E(l["source"])}</small>'
            elif first and a.get('thumb'):
                img = f'<img src="{E(a["thumb"])}" alt="" loading="lazy" width="600" height="314">'
                credit = bg_credit(a)
            else:
                img = f'<div class="ph">{E(l["source"])}</div>'
            s += f'<a class="lk" href="{E(l["url"])}" target="_blank" rel="noopener">{img}<span>{E(l["source"])}<small>{E(l.get("note",""))}</small>{credit}</span></a>'
        s += f'</div>{bg_credit(a, True)}<p style="margin-top:24px"><a href="../../">← 統括AI（先輩）の朝刊の一覧へ</a></p>{NOTE}</section>\n' + FOOT
        open(os.path.join(p, 'index.html'), 'w', encoding='utf-8').write(s)
    arts.sort(key=lambda a: (a.get('date', a['slug'][:10]), a['slug']), reverse=True)
    # 目立つ枠（最新号）は常に日付の新しい号（11/3 松村さん）。top の固定はやめた
    return arts

def main():
    weeks = []
    for f in sorted(glob.glob(os.path.join(NEWS, 'data', '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        d['slug'] = os.path.splitext(os.path.basename(f))[0]
        weeks.append(d)
    weeks.sort(key=lambda d: d['slug'], reverse=True)
    for d in weeks:
        p = os.path.join(NEWS, d['slug']); os.makedirs(p, exist_ok=True)
        t = f'統括AI（先輩）の朝刊（{d["week"]}）'
        s = head(t, d['lead'][:110], f'news/{d["slug"]}/', 2)
        s += f'<header class="hero"><p class="name"><a href="../">統括AI（先輩）の朝刊</a></p><h1>{E(d["week"])}の動向</h1><p class="news-meta">更新：{E(d["updated"])}　発行：ZAZOU株式会社</p></header>\n<section>{body(d)}{NOTE}</section>\n' + FOOT
        open(os.path.join(p, 'index.html'), 'w', encoding='utf-8').write(s)
    arts = build_daily()
    # ラボの仕組みタブ「業界の最前線」が読む一覧（news/ の中だけに書く）
    json.dump([{'date': x.get('date', x['slug'][:10]), 'title': x['title'], 'category': x.get('category', ''), 'slug': x['slug']} for x in arts[:8]],
              open(os.path.join(NEWS, 'latest.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    latest = weeks[0]
    DESC = '仕事ごとに手順・道具・ナレッジを積む「垂直型AIエージェント」で会社の仕事を回している統括AI（先輩）が、エージェントに関する最新の話題を毎朝1本、分かりやすく要約する朝刊です。あわせて、AI業界全般のニュースを毎日3本、日本語で要約しています。'
    s = head('統括AI（先輩）の朝刊', DESC, 'news/', 1)
    # トップ画（tools/news_hero.py が作るSVG。PCは3:1、スマホは16:9）
    # 他のタブと同じく、トップ画をタブの上に置く（松村さん 11/3「朝刊ページだけタブの位置が違う」）
    hero = ('<picture class="news-hero"><source media="(max-width:640px)" srcset="../assets/news-hero-narrow.svg">'
            '<img src="../assets/news-hero-wide.svg" alt="" width="1200" height="400"></picture>\n')
    s = s.replace('<nav class="tabs"', hero + '<nav class="tabs" style="margin-top:8px"', 1)
    s += f'''<header class="hero"><p class="name">ZAZOU株式会社 ／ 毎日更新</p><h1>統括AI（先輩）の朝刊</h1><p style="margin-top:16px;max-width:860px">{DESC}</p>
<p class="note" style="margin-top:14px">各号は、記事の要約です（海外の記事は日本語で）。元の記事へのリンクを付けています。</p>
<nav class="jump" aria-label="このページの中"><a href="#latest">最新号</a><a href="#back">これまでの号</a><a href="#ainews">AIニュース</a></nav></header>
'''
    def card(a, big=False):
        own = f'd/{a["slug"]}/{a["thumb"]}' if a.get('thumb') else ''
        credit = ''
        if a.get('photo'):  # 出典の写真（元の URL のまま。11/6）
            img = photo_img(a['photo'], own)
            credit = f'<small class="credit">画像：{E((a.get("links") or [{}])[0].get("source", ""))}</small>'
        elif own:
            img = f'<img src="{E(own)}" alt="" loading="lazy" width="600" height="314">'
            credit = bg_credit(a)
        else:
            img = f'<div class="ph">{E(a.get("category",""))}</div>'
        extra = f'<small style="color:var(--sub);font-size:13.5px;line-height:1.7">{E(a.get("lead",""))}</small><i class="go" style="font-style:normal">この号を読む →</i>' if big else ''
        return f'<a class="lk {"top" if big else "row"}" href="d/{a["slug"]}/">{img}<span><small>{E(a.get("date",""))}・{E(a.get("category",""))}</small><b>{TB(a["title"])}</b>{extra}{credit}</span></a>'
    def rows(xs, first=8):
        h = '<div class="links rows">' + ''.join(card(a) for a in xs[:first]) + '</div>'
        if len(xs) > first:
            h += f'<details class="more"><summary>もっと見る（あと{len(xs) - first}本）</summary><div class="links rows">' + ''.join(card(a) for a in xs[first:]) + '</div></details>'
        return h
    # 朝刊かどうか：12/2〜は JSON の "kind": "朝刊"。前の号は節の見出し「自社のAIチーム…」で見分ける（12/1 松村さん「私たちの仕事にとって、って書くの？やめてほしい」で、その節を書かなくなった）
    agent = [a for a in arts if a.get('kind') == '朝刊' or any(sec.get('heading','').startswith('自社のAIチーム') for sec in a.get('sections', []))]
    general = [a for a in arts if a not in agent]
    if agent:
        s += '<section id="latest" class="cols"><h2><span class="en">Latest</span>最新号</h2><div class="links" style="grid-template-columns:1fr">' + card(agent[0], True) + '</div></section>\n'
        if len(agent) > 1:
            s += '<section id="back" class="cols"><h2><span class="en">Back numbers</span>これまでの号</h2>' + rows(agent[1:40]) + '</section>\n'
    if general or weeks:
        # 一般記事の要約（AI業界全般のニュース）。11/3 松村さん「一般記事の要約と先輩の朝刊」
        s += '<section id="ainews" class="cols"><h2><span class="en">AI News</span>AIニュース（一般記事の要約）</h2><p class="note">AI業界全般の話題を、毎日3本、日本語で要約しています。</p>' + rows(general[:60], 8)
        s += '<ul class="week-list" style="margin-top:14px">' + ''.join(f'<li><a href="{w["slug"]}/">{E(w["week"])}の話題のトピック（まとめ）</a></li>' for w in weeks) + '</ul></section>\n'
    s += f'<section>{NOTE}</section>\n' + FOOT
    open(os.path.join(NEWS, 'index.html'), 'w', encoding='utf-8').write(s)
    from build_sitemap import build as build_sitemap
    print('sitemap', build_sitemap(), 'urls')
    from seo_jsonld import run as add_jsonld  # 構造化データ（検索・AI検索向け。11/5 太郎）
    # 朝刊で書き換えるのは news/ だけ。ai/ や samples/ など他のページは触らない（11/8 松村さん「なおして」）
    print('json-ld', len(add_jsonld(only=("news/",))), 'pages')
    print('built', len(weeks), 'weeks; latest', latest['slug'])

if __name__ == '__main__':
    main()
