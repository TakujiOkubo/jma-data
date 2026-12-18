"""publish_transcript_ja.py — render a reviewed Japanese press-conference transcript
(markdown) as a free page on the public site. Path C: the text is Takuji's reviewed
draft, carried over unchanged; this script only re-skins it.

    python builder/publish_transcript_ja.py --page ueda-2026-09-18 --check   # gates only, writes nothing
    python builder/publish_transcript_ja.py --page ueda-2026-09-18           # gates, then writes the page

One entry per page in PAGES. First use: Governor Ueda's press conference of
18 September 2026 (the draft in the report's drafts folder on the JMA drive, reviewed
by Takuji on 2026-09-19). Second: Board member Koeda's Kumamoto press conference of
15 October 2026 (added 2026-10-15; no opening statement, so two sections, not three).

Every structural rule asserts its own match count, so a transcript in a different
shape stops the publish instead of shipping a page this script no longer understands.
The paid-subscription card is copied from a delivered free page, not re-authored,
so it cannot drift from the site-wide wording.
"""
import html
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- page settings
# Outlets that must never appear on a page (reporters and media are not named).
MEDIA = ('毎日新聞', '朝日新聞', '日経', '日本経済新聞', 'ロイター', 'ブルームバーグ', '時事通信', '共同通信',
         '読売', 'NHK', '熊本日日', 'テレビ東京', 'TBS', '東京新聞', '東洋経済')
PAGES = {
    'ueda-2026-09-18': dict(
        SRC=(r'G:\My Drive\JMA drive\Research2026\reports\2026-09\2026-09-19-ueda-presser-transcript'
             r'\drafts\2026-09-19-ueda-presser-transcript-ja-v03-takuji.md'),
        SLUG='2026-09-18-boj-ueda-presser-transcript',
        VIDEO_ID='DpxsNUutPi4',
        VIDEO_OWNER='Bank of Japan',
        POST_URL='https://takujiokubo.substack.com/p/boj-ueda-virtually-no-chance-of-an',
        DATE_EN='18 September 2026',
        TITLE_JA='植田総裁 記者会見（2026年9月18日）',   # "文字起こし" dropped at Takuji's request, 2026-09-19
        TITLE_EN="Governor Ueda's press conference, 18 September 2026: Japanese transcript",
        NOTICE_EN=("This is an unofficial transcript prepared by Yen Macro Research. Once the Bank of Japan "
                   "publishes its official transcript, expected on 24 September, please refer to that instead."),
        NOTICE_JA=("本稿はYen Macro Researchによる非公式の文字起こしです。日本銀行が公式の記者会見要旨を"
                   "公表した後（9月24日の予定）は、そちらをご参照ください。"),
        SPEAKER='植田総裁', N_QUESTIONS=25, N_SECTIONS=3, MIN_PARAS=70, MIN_TS=25,
        NAMES=()),
    'koeda-2026-10-15': dict(
        SRC=(r'G:\My Drive\JMA drive\Research2026\reports\2026-10\2026-10-15-koeda-presser-transcript'
             r'\drafts\2026-10-15-koeda-presser-transcript-ja-v02-claude.md'),
        SLUG='2026-10-15-boj-koeda-presser-transcript',
        VIDEO_ID='wq4CnCmcKkc',
        VIDEO_OWNER='日テレNEWS',
        POST_URL=None,   # no article yet
        DATE_EN='15 October 2026',
        TITLE_JA='小枝審議委員 記者会見（2026年10月15日）',
        TITLE_EN="Board member Koeda's press conference in Kumamoto, 15 October 2026: Japanese transcript",
        NOTICE_EN=("This is an unofficial transcript prepared by Yen Macro Research. Once the Bank of Japan "
                   "publishes its official transcript, please refer to that instead."),
        NOTICE_JA=("本稿はYen Macro Researchによる非公式の文字起こしです。日本銀行が公式の記者会見要旨を"
                   "公表した後は、そちらをご参照ください。"),
        SPEAKER='小枝委員', N_QUESTIONS=10, N_SECTIONS=2, MIN_PARAS=40, MIN_TS=15,
        # reporters named in the annotated source; none may reach the page
        NAMES=('樋口', '和田', '岡田', '竹部', '高橋', '長野', '早川', '藤岡', '吉田')),
    'ueda-2026-10-30': dict(
        SRC=(r'G:\My Drive\JMA drive\Research2026\reports\2026-10\2026-10-30-ueda-presser-transcript'
             r'\drafts\2026-10-30-ueda-presser-transcript-ja-v02-claude.md'),
        SLUG='2026-10-30-boj-ueda-presser-transcript',
        VIDEO_ID='7BHDgrGTQqI',
        VIDEO_OWNER='Bank of Japan',
        POST_URL=None,   # the Substack report links to this page; add its URL once it is out
        DATE_EN='30 October 2026',
        TITLE_JA='植田総裁 記者会見（2026年10月30日）',
        TITLE_EN="Governor Ueda's press conference, 30 October 2026: Japanese transcript",
        NOTICE_EN=("This is an unofficial transcript prepared by Yen Macro Research. Once the Bank of Japan "
                   "publishes its official transcript, please refer to that instead."),
        NOTICE_JA=("本稿はYen Macro Researchによる非公式の文字起こしです。日本銀行が公式の記者会見要旨を"
                   "公表した後は、そちらをご参照ください。"),
        SPEAKER='植田総裁', N_QUESTIONS=26, N_SECTIONS=3, MIN_PARAS=70, MIN_TS=25,
        # reporters and outlets named in the annotated source; none may reach the page
        NAMES=('赤間', '佐々木', '鈴木', '田中', '木原', '藤岡', '井上', '榊原', '多田', '井出野', '畑中',
               '薄井', '古屋敷', '清水', '土屋', '伊藤', '和田', '岩田', '直井', '高岡', '高橋', '岡本',
               '吉岡', '石田', '上田', '笹井', 'ニッキン', '西日本新聞', '北海道新聞', 'ニュースソクラ',
               'マーケットニュース', '新聞', '通信')),
    'asada-2026-11-12': dict(
        SRC=(r'G:\My Drive\JMA drive\Research2026\reports\2026-11\2026-11-12-asada-presser-transcript'
             r'\drafts\2026-11-12-asada-presser-transcript-ja-v01-claude.md'),
        SLUG='2026-11-12-boj-asada-presser-transcript',
        VIDEO_ID='4yDG9Ay9E9w',
        VIDEO_OWNER='日テレNEWS',
        POST_URL=None,   # no article yet
        DATE_EN='12 November 2026',
        TITLE_JA='浅田審議委員 記者会見（2026年11月12日）',
        TITLE_EN="Board member Asada's press conference in Nagasaki, 12 November 2026: Japanese transcript",
        NOTICE_EN=("This is an unofficial transcript prepared by Yen Macro Research. Once the Bank of Japan "
                   "publishes its official transcript, please refer to that instead."),
        NOTICE_JA=("本稿はYen Macro Researchによる非公式の文字起こしです。日本銀行が公式の記者会見要旨を"
                   "公表した後は、そちらをご参照ください。"),
        EN_ONLY=True,    # 2026-11-12 (Takuji): English-only opening
        # no opening statement (two sections); 9 time stamps, measured on the trimmed 38:13 video
        SPEAKER='浅田委員', N_QUESTIONS=7, N_SECTIONS=2, MIN_PARAS=40, MIN_TS=8,
        # reporters named in the annotated source; none may reach the page
        NAMES=('田中', '木原', '長原', '牧野', '木下', '伊沢', '上田', '新聞', '通信')),
    'ueda-2026-12-18': dict(
        SRC=(r'G:\My Drive\JMA drive\Research2026\reports\2026-12\2026-12-18-ueda-presser-transcript'
             r'\drafts\2026-12-18-ueda-presser-transcript-ja-v02-claude.md'),
        SLUG='2026-12-18-boj-ueda-presser-transcript',
        VIDEO_ID='hSJ8qD-lE1o',
        VIDEO_OWNER='Bank of Japan',
        POST_URL=None,   # the December report links to this page; add its URL once it is out
        DATE_EN='18 December 2026',
        TITLE_JA='植田総裁 記者会見（2026年12月18日）',
        TITLE_EN="Governor Ueda's press conference, 18 December 2026: Japanese transcript",
        NOTICE_EN=("This is an unofficial transcript prepared by Yen Macro Research. Once the Bank of Japan "
                   "publishes its official transcript, please refer to that instead."),
        NOTICE_JA=("本稿はYen Macro Researchによる非公式の文字起こしです。日本銀行が公式の記者会見要旨を"
                   "公表した後は、そちらをご参照ください。"),
        SPEAKER='植田総裁', N_QUESTIONS=21, N_SECTIONS=3, MIN_PARAS=55, MIN_TS=20,
        # reporters and outlets named in the annotated source; none may reach the page
        NAMES=('木原', '榊原', '赤間', '田中', '井上', '伊藤', '竹内', '多田', '古屋敷', '尾形', '土屋', '古市',
               '清水', '和田', '藤岡', '黒崎', '河本', '吉岡', '上田', '共同通信', 'ロイター', 'ニッキン',
               'Arc Times', 'ニュースソクラ', 'マーケットニュース', '東洋経済', '新聞', '通信')),
    'ueda-2026-11-30': dict(
        SRC=(r'G:\My Drive\JMA drive\Research2026\reports\2026-11\2026-11-30-ueda-presser-transcript'
             r'\drafts\2026-11-30-ueda-presser-transcript-ja-v01-claude.md'),
        SLUG='2026-11-30-boj-ueda-presser-transcript',
        VIDEO_ID='TgW_D0W4-6Q',
        VIDEO_OWNER='日テレNEWS',
        POST_URL=None,   # the December report will link to this page; add its URL once it is out
        DATE_EN='30 November 2026',
        TITLE_JA='植田総裁 記者会見（2026年11月30日）',   # 名古屋 dropped at Takuji's request, 2026-11-30
        TITLE_EN="Governor Ueda's press conference in Nagoya, 30 November 2026: Japanese transcript",
        NOTICE_EN=("This is an unofficial transcript prepared by Yen Macro Research. Once the Bank of Japan "
                   "publishes its official transcript, please refer to that instead."),
        NOTICE_JA=("本稿はYen Macro Researchによる非公式の文字起こしです。日本銀行が公式の記者会見要旨を"
                   "公表した後は、そちらをご参照ください。"),
        # no opening statement (two sections); time stamps are times in NTV's live-stream video
        NO_TS=True, NO_OWNER=True,   # 2026-11-30 (Takuji): no time stamps, no "(日テレNEWS, YouTube)"
        SPEAKER='植田総裁', N_QUESTIONS=11, N_SECTIONS=2, MIN_PARAS=40, MIN_TS=25,
        # reporters and outlets named in the annotated source; none may reach the page
        NAMES=('赤間', '木原', '竹内', '岡本', '藤岡', '伊藤', '佐藤', '佐々木', '薄井', '和田', '大山',
               '小山', '尾山', '中部経済', '中日', '新聞', '通信')),
}
_args = sys.argv[1:]
assert '--page' in _args and _args.index('--page') + 1 < len(_args), f'--page one of {sorted(PAGES)}'
PAGE = _args[_args.index('--page') + 1]
assert PAGE in PAGES, f'--page one of {sorted(PAGES)}'
EN_ONLY = False   # default: the 2026-09 layout (Japanese headline, EN + JA notice)
# 2026-11-30 (Takuji): per-page options for the Ueda Nagoya page. NO_TS drops every time
# stamp (and its video link) from the page; NO_OWNER drops "(broadcaster, YouTube)" after
# the video link. The draft keeps its time stamps either way.
NO_TS = False
NO_OWNER = False
globals().update(PAGES[PAGE])
# 2026-11-12 (Takuji): the page is for an English audience, so everything above the
# transcript is English only, says the transcript is in Japanese, and names neither
# YouTube nor the broadcaster. Set per page with EN_ONLY=True.
LANGUAGE_EN = ('The transcript is in Japanese, the language of the press conference. '
               'We do not provide a translation.')
PERK_FROM = os.path.join(REPO, '2026-08-21-canada-gross-net', 'index.html')   # disclaimer source
# Subscription card. 2026-09-19 (Takuji): a page-specific card leading with BoJ-PSI.
# 2026-10-30 (Takuji): one card for every free page, leading with the yen repatriation
# monitor; it is now build_panel.PERK_HTML, and is copied here from a delivered free page
# like the disclaimer, so the transcript pages cannot drift from the report pages.
SPEAKERS = {SPEAKER, '質問', '司会', '幹事社'}
CLS = {SPEAKER: 'a', '質問': 'q', '司会': 'mod', '幹事社': 'mod'}


def ts_link(m):
    if NO_TS:
        return ''
    h, mi, s = int(m.group(1)), int(m.group(2)), int(m.group(3))
    sec = h * 3600 + mi * 60 + s
    return (f'<a class="ts" href="https://www.youtube.com/watch?v={VIDEO_ID}&amp;t={sec}s">'
            f'{m.group(1)}:{m.group(2)}:{m.group(3)}</a>')


TS = re.compile(r'［(\d+):(\d\d):(\d\d)］')


def render(md):
    lines = md.split('\n')
    # the draft's own header (title, date, note, video line) ends at the first rule
    first_rule = lines.index('---')
    body = [l for l in lines[first_rule + 1:] if l.strip() != '---']
    out, paras, speaker = [], [], None
    counts = {'h2': 0, 'h3': 0, 'label': 0, 'cont': 0}
    for l in body:
        if not l.strip():
            continue
        if l.startswith('### '):
            m = re.match(r'### (質問\d+(?:（幹事社）)?)［(\d+):(\d\d):(\d\d)］: (.+)$', l)
            assert m, l
            t = TS.sub(ts_link, f'［{m.group(2)}:{m.group(3)}:{m.group(4)}］')
            out.append(f'<h3><span class="qn">{html.escape(m.group(1))}</span> {t}<br>'
                       f'<span class="qt">{html.escape(m.group(5))}</span></h3>')
            counts['h3'] += 1
            speaker = None
        elif l.startswith('## '):
            m = re.match(r'## ([^［]+)(?:［(\d+):(\d\d):(\d\d)］)?$', l)
            assert m, l
            t = (' ' + TS.sub(ts_link, f'［{m.group(2)}:{m.group(3)}:{m.group(4)}］')) if m.group(2) else ''
            out.append(f'<h2>{html.escape(m.group(1))}{t}</h2>')
            counts['h2'] += 1
            speaker = None
        elif l.startswith('**'):
            m = re.match(r'\*\*([^*]+)\*\*(?:［(\d+):(\d\d):(\d\d)］)?: (.+)$', l)
            assert m and m.group(1) in SPEAKERS, l
            speaker = m.group(1)
            t = (' ' + TS.sub(ts_link, f'［{m.group(2)}:{m.group(3)}:{m.group(4)}］')) if m.group(2) else ''
            cls = CLS[speaker]
            out.append(f'<p class="{cls}"><strong>{html.escape(speaker)}</strong>{t}'
                       f'：{html.escape(m.group(5))}</p>')
            paras.append(m.group(5))
            counts['label'] += 1
        else:
            assert speaker, ('continuation paragraph with no speaker', l)
            assert not l.startswith(('#', '>', '*')), l
            cls = CLS[speaker]
            out.append(f'<p class="{cls} cont">{html.escape(l)}</p>')
            paras.append(l)
            counts['cont'] += 1
    return '\n'.join(out), paras, counts


CSS = """
  *{margin:0;padding:0;box-sizing:border-box}
  body{font-family:'PT Serif',Georgia,serif;background:#FCFBF8;color:#2a2a28;
       line-height:1.7;padding:40px 20px 80px;max-width:880px;margin:0 auto}
  a{color:#3b65a2;text-decoration:none}
  a:hover{color:#2c4d7e;text-decoration:underline}
  .text{max-width:680px;margin-left:auto;margin-right:auto}
  .mrow{display:flex;justify-content:space-between;align-items:flex-end;
        padding-bottom:12px;border-bottom:2px solid #1c1c1c}
  .mrow img{height:24px;width:auto;display:block;flex:none}
  .mdate{font:400 12px 'Public Sans',sans-serif;color:#737373}
  .mrow2{display:flex;justify-content:space-between;align-items:baseline;padding-top:6px}
  .tagline{font:italic 400 12px 'PT Serif',serif;color:#8a8a82}
  .slabel{font:600 10.5px 'Public Sans',sans-serif;letter-spacing:1.6px;
          color:#a08a5f;text-transform:uppercase}
  .banner{background:#f2f1ec;border:1px solid #e2e0d8;padding:11px 18px;
          margin:22px auto 0;max-width:680px;
          font:400 13px/1.6 'Public Sans',sans-serif;color:#54544e}
  .banner p+p{margin-top:6px}
  .btn{display:inline-block;margin-top:12px;background:#3b65a2;color:#fff;
       font:600 14px 'Public Sans',sans-serif;text-decoration:none;
       padding:9px 16px;border-radius:4px}
  .btn:hover{background:#2c4d7e;color:#fff;text-decoration:none}
  .perkbox{margin:18px 0 0;border:1px solid #3b65a2;border-left:5px solid #3b65a2;
           background:#f4f6fa;padding:20px 24px}
  .perkbox h3{margin:0 0 6px;font:700 20px/1.3 'PT Serif',serif;color:#3b65a2}
  .perkbox .perk{margin:0;font:400 15.5px/1.6 'Public Sans',sans-serif;color:#2c2c2a}
  .perkbox .btn{margin-top:14px;font-size:15px;padding:11px 22px}
  .perkbox.end{margin-top:56px}
  .perkbox .perklist{margin:4px 0 10px 20px;font:400 15.5px/1.6 'Public Sans',sans-serif;color:#2c2c2a}
  .perkbox .perklist li{margin:0 0 6px}
  .perkbox .perklist strong{font-weight:600;color:#1c1c1c}
  .more-articles{margin:14px auto 0;max-width:680px;
       font:400 13.5px 'Public Sans',sans-serif;color:#54544e}
  header{margin-top:36px}
  header h1{font:700 30px/1.35 'PT Serif','Hiragino Mincho ProN','Yu Mincho',serif;
            color:#1c1c1c;margin:0 0 10px}
  header .en{font:400 16px/1.5 'PT Serif',serif;color:#54544e;margin:0 0 12px}
  header .meta{font:400 13px 'Public Sans',sans-serif;color:#737373;margin-bottom:6px}
  .ja{font-family:'Hiragino Kaku Gothic ProN','Hiragino Sans','Yu Gothic','Meiryo',sans-serif;
      font-size:16px;line-height:1.95;color:#2a2a28}
  .ja h2{font:700 22px/1.4 'Hiragino Mincho ProN','Yu Mincho','PT Serif',serif;color:#1c1c1c;
         margin:52px 0 14px;border-top:2px solid #1c1c1c;padding-top:14px}
  .ja h3{font:700 17px/1.5 'Hiragino Kaku Gothic ProN','Yu Gothic','Meiryo',sans-serif;
         color:#1c1c1c;margin:40px 0 10px}
  .ja h3 .qt{font-weight:400;color:#54544e;font-size:15.5px}
  .ja p{margin:0 0 14px}
  .ja p.q{background:#f2f1ec;border-left:3px solid #c9c6ba;padding:10px 14px;color:#3d3d39}
  .ja p.q.cont{margin-top:-14px;padding-top:0}
  .ja p.mod{font-size:14px;color:#737373}
  .ja strong{font-weight:700}
  a.ts{font:500 12.5px 'Public Sans',sans-serif;color:#3b65a2;white-space:nowrap}
  .disclaimer{font:400 10.5px/1.55 'Public Sans',sans-serif;color:#9a9a92;
              margin:14px auto 0;max-width:680px}
  .nav{font:400 12px 'Public Sans',sans-serif;color:#9a9a92;margin:10px auto 0;max-width:680px}
  @media(max-width:640px){
    body{padding:24px 12px 48px}
    header h1{font-size:23px}
    .ja{font-size:15.5px}
  }
"""


def main():
    check = '--check' in sys.argv
    md = open(SRC, encoding='utf-8').read()
    body_html, paras, counts = render(md)
    if NO_TS:   # the emptied time-stamp slots leave a stray space before the colon / line break
        body_html = (body_html.replace('</strong> ：', '</strong>：').replace('</span> <br>', '</span><br>')
                     .replace(' </h2>', '</h2>'))

    canada = open(PERK_FROM, encoding='utf-8').read()
    perks = re.findall(r'<div class="perkbox">.*?</div>', canada, re.S)
    assert len(perks) == 1, len(perks)
    perk = perks[0]
    disc = re.findall(r'<p class="disclaimer">.*?</p>', canada, re.S)
    assert len(disc) == 1, len(disc)

    if EN_ONLY:
        # 2026-11-12 (Takuji): only paid members view the page, so no subscription card
        perk = ''
    article = f'<a href="{POST_URL}">Read the article</a> · ' if POST_URL else ''
    watch = f'<a href="https://www.youtube.com/watch?v={VIDEO_ID}">Watch the press conference</a>'
    if EN_ONLY:
        tab_title = TITLE_EN
        notice_html = (f'  <p lang="en">{html.escape(NOTICE_EN)}</p>\n'
                       f'  <p lang="en">{html.escape(LANGUAGE_EN)}</p>')
        head_html = f'  <h1 lang="en">{html.escape(TITLE_EN)}</h1>'
        meta = f'{article}{watch}. Each time stamp links to that point in the video.'
    else:
        tab_title = TITLE_JA
        notice_html = (f'  <p lang="en">{html.escape(NOTICE_EN)}</p>\n'
                       f'  <p>{html.escape(NOTICE_JA)}</p>')
        head_html = (f'  <h1>{html.escape(TITLE_JA)}</h1>\n'
                     f'  <p class="en" lang="en">{html.escape(TITLE_EN)}</p>')
        meta = f'{article}{watch} ({VIDEO_OWNER}, YouTube). Each time stamp links to that point in the video.'
        if NO_OWNER and NO_TS:
            meta = f'{article}{watch}.'
        assert not (NO_OWNER ^ NO_TS), 'NO_OWNER and NO_TS are only implemented together'

    page = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(tab_title)} | Yen Macro Research</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=PT+Serif:ital,wght@0,400;0,700;1,400;1,700&amp;family=Public+Sans:wght@400;500;600;700&amp;display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<div class="text" lang="en">
  <div class="mrow">
    <img src="../assets/yenmacro-logo.png" alt="Yen Macro Research">
    <span class="mdate">{DATE_EN}</span>
  </div>
  <div class="mrow2">
    <span class="tagline"></span>
    <span class="slabel">Transcript</span>
  </div>
</div>

<div class="banner top">
{notice_html}
</div>

<header class="text">
{head_html}
  <div class="meta" lang="en">{meta}</div>
  <div lang="en">
  {perk}
  </div>
</header>

<article class="text ja">
{body_html}
</article>

<div class="text" lang="en">
  {perk.replace('class="perkbox"', 'class="perkbox end"', 1)}
</div>
<p class="more-articles" lang="en">More articles: <a href="https://takujiokubo.substack.com">takujiokubo.substack.com</a></p>
{disc[0].replace('<p class="disclaimer">', '<p class="disclaimer" lang="en">', 1)}
<p class="nav" lang="en"><a href="https://takujiokubo.substack.com">takujiokubo.substack.com</a></p>
</body>
</html>
"""

    # ------------------------------------------------------------ gates
    G = []

    def gate(name, ok, detail=''):
        G.append((name, bool(ok), detail))

    q_heads = re.findall(r'^### 質問\d+', md, re.M)
    gate(f'source has {N_QUESTIONS} question headings', len(q_heads) == N_QUESTIONS, len(q_heads))
    gate(f'page has {N_QUESTIONS} question headings', page.count('<span class="qn">') == N_QUESTIONS, page.count('<span class="qn">'))
    gate(f'page has {N_SECTIONS} section headings', counts['h2'] == N_SECTIONS and page.count('<h2>') == N_SECTIONS,
         f"{counts['h2']} rendered (冒頭, [総裁冒頭説明,] 質疑応答; the draft's date line is header)")
    # every paragraph of the reviewed text appears on the page, in order, unchanged
    text = html.unescape(re.sub(r'<[^>]+>', '', body_html))
    pos, missing = 0, []
    for p in paras:
        i = text.find(p, pos)
        if i < 0:
            missing.append(p[:30])
        else:
            pos = i + len(p)
    gate('every reviewed paragraph present, in order, verbatim', not missing and len(paras) > MIN_PARAS,
         f'{len(paras)} paragraphs, {len(missing)} missing')
    src_chars = sum(len(p) for p in paras)
    gate('no text added inside the transcript', len(re.sub(r'\s', '', text)) - src_chars < 3000,
         f'body text {len(text)} chars vs {src_chars} paragraph chars (difference = speaker labels, headings, timestamps)')
    n_ts_src = len(TS.findall(md))
    n_links = page.count('class="ts"')
    if NO_TS:
        gate('no time stamps on the page', n_links == 0 and not TS.search(page)
             and not re.search(r'\d:\d\d:\d\d', page) and 'time stamp' not in page, f'{n_links} links')
        gate('no broadcaster or YouTube named', VIDEO_OWNER not in page and 'YouTube)' not in page, '')
    else:
        gate('every timestamp became a video link', n_links == n_ts_src and n_ts_src > MIN_TS,
             f'{n_links} links / {n_ts_src} timestamps')
    if EN_ONLY:
        gate('no subscription card or subscribe button',
             'perkbox' not in page.split('</style>', 1)[1] and 'Paid subscribers get' not in page
             and not re.search(r'>\s*Subscribe', page), '')
    else:
        gate('subscription card present twice (top and end)',
             page.count('Paid subscribers get Yen Macro Monitors') == 2 and page.count('class="perkbox') == 2, '')
        li = re.findall(r'<li><strong>([^<]+)</strong>', page)
        gate('card leads with the repatriation monitor, then BoJ-PSI and the yield-curve model (both cards)',
             li == ['Yen repatriation monitor', 'BoJ Policy Stance Indicator', 'JGB yield-curve model'] * 2, li)
        gate('card names the slide decks (both cards)', page.count('presentation slide decks') == 2, '')
    if EN_ONLY:
        top = page.split('<article', 1)[0]
        gate('opening is English only (no Japanese above the transcript)',
             not re.search(r'[぀-ヿ㐀-鿿＀-￯]', top), '')
        gate('opening names neither YouTube nor the broadcaster',
             'YouTube' not in top.replace('youtube.com/watch', '') and VIDEO_OWNER not in top, '')
        gate('English headline and notice, with the language note',
             f'<h1 lang="en">{html.escape(TITLE_EN)}</h1>' in page and NOTICE_EN.split('.')[0] in page
             and LANGUAGE_EN.split('.')[0] in page, '')
    else:
        gate('headline without 文字起こし', f'<h1>{TITLE_JA}</h1>' in page
             and '文字起こし（2026' not in page, '')
        gate('notice present (EN and JA)', NOTICE_EN.split('.')[0] in page and '非公式の文字起こし' in page, '')
    gate('article link present' if POST_URL else 'no article link (none yet)',
         page.count(POST_URL) == 1 if POST_URL else 'Read the article' not in page, '')
    # absence gates
    # 日経平均 is the stock index, not the newspaper; it alone is exempt from the 日経 check
    scan = page.replace('日経平均', '')
    for bad in ('〔', '字幕', 'free to use and reproduce', 'Download', '.csv', 'Whisper', '機械',
                *MEDIA, *NAMES):
        gate(f'absent: {bad}', bad not in scan, scan.count(bad))

    w = max(len(n) for n, _, _ in G)
    for n, ok, d in G:
        print(f"{'PASS' if ok else 'FAIL'}  {n.ljust(w)}  {d}")
    if not all(ok for _, ok, _ in G):
        sys.exit('gates failed — nothing written')
    if check:
        print('--check: all gates pass, nothing written')
        return
    d = os.path.join(REPO, SLUG)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
    print('written', os.path.join(d, 'index.html'), len(page.encode('utf-8')), 'bytes')


if __name__ == '__main__':
    main()
