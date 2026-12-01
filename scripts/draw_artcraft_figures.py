"""Original editable editorial diagrams; not screenshots or usage evidence."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'site/static/img'
BG = '#f5f2e9'
INK = '#173f37'
GREEN = '#1e705d'
MUTED = '#5a6b60'
GOLD = '#e5b95c'
WHITE = '#fffef9'
FONT = 'C:/Windows/Fonts/YuGothB.ttc'
REG = 'C:/Windows/Fonts/YuGothM.ttc'


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else REG, size)


def page(label, title, subtitle):
    im = Image.new('RGB', (1440, 810), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 24, 810), fill=GREEN)
    d.text((80, 53), label, font=font(25), fill=GREEN)
    d.text((80, 116), title, font=font(63), fill=INK)
    d.text((83, 216), subtitle, font=font(28, False), fill=MUTED)
    d.line((80, 733, 1360, 733), fill='#cbd4c8', width=2)
    d.text((80, 754), 'AI相談  /  ArtCraftと、作り続ける自由', font=font(22, False), fill=MUTED)
    return im, d


def card(d, box, n, title, lines, accent=GREEN):
    x, y, xx, yy = box
    d.rounded_rectangle(box, radius=20, fill=WHITE, outline='#d5ddd2', width=2)
    d.ellipse((x+26, y+25, x+89, y+88), fill=accent)
    d.text((x+44, y+29), n, font=font(35), fill=WHITE)
    d.text((x+26, y+113), title, font=font(39), fill=INK)
    for i, line in enumerate(lines):
        d.text((x+26, y+184+i*49), line, font=font(28, False), fill=MUTED)


def arrow(d, x, y, width=62):
    d.line((x, y, x+width, y), fill=GREEN, width=7)
    d.polygon([(x+width,y), (x+width-18,y-13), (x+width-18,y+13)], fill=GREEN)


def save(im, name):
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / f'blog-artcraft-20261201-{name}.png', optimize=True)


def main():
    im,d = page('MAKE IT YOURS', 'その1文字の修正に、', '無料編集ソフトArtCraftから考える、道具を選ぶ自由。')
    d.text((80, 300), '来月も課金？', font=font(106), fill=INK)
    d.rounded_rectangle((83, 491, 1180, 646), radius=16, fill=GREEN)
    d.text((119, 519), '直したいのは「日付」だけ。', font=font(60), fill=WHITE)
    save(im, 'hero')

    im,d = page('01 / 身近な用途', 'まずは、いつもの修正から。', '大きな移行を決める前に、自分に必要な作業をひとつ。')
    card(d,(80,302,490,674),'1','チラシの価格',['価格を差し替える','PhotoCraft'])
    card(d,(515,302,925,674),'2','バナーの日付',['開催日を書き換える','画像・図形の編集'])
    card(d,(950,302,1360,674),'3','動画の最後',['数秒をカットする','FilmCraft'])
    save(im,'examples')

    im,d = page('02 / ファイルを持っていく', '原本を残す。コピーで試す。', 'PSD対応は入口。見え方も保存結果も、自分のデータで確認。')
    for box,n,title,lines in [((80,311,447,666),'1','開く',['コピーを用意','文字・効果を確認']),((535,311,902,666),'2','直して保存',['いつもの修正','別名で保存']),((990,311,1360,666),'3','開き直す',['見え方を比べる','編集を続けられる？'])]:
        card(d,box,n,title,lines)
    arrow(d,458,486,61)
    arrow(d,914,486,61)
    save(im,'files')

    im,d = page('03 / 費用を分ける', '無料の編集と、有料のAIは別。', '「何が必要か」と「何に払うか」を、自分で決める。')
    card(d,(80,308,704,670),'A','画像・動画の編集',['無料のCrafting Apps','いつもの編集を試す'])
    card(d,(735,308,1360,670),'B','AIで画像・動画を生成',['別途、有料プランなど','利用条件と費用を確認'],accent='#9b6d23')
    save(im,'cost')

    im,d = page('04 / SOFTWARE JUSTICE', '作品は、自分の手元に。', '作る自由と、道具を選び直す自由を。')
    for box,n,title,lines in [((80,310,490,670),'1','続ける',['必要な機能で','作り続ける']),((515,310,925,670),'2','選び直す',['ファイルを持って','別の道具へ']),((950,310,1360,670),'3','学ぶ',['小さく試して','できることを増やす'])]:
        card(d,box,n,title,lines)
    save(im,'freedom')
    print('5 original diagrams generated: 1440 x 810')


if __name__ == '__main__':
    main()
