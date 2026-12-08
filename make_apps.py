#!/usr/bin/env python3
"""从 index.html（簿記的壳）生成别的科目的 App：bjt/、toeic/ 各一份 index.html 和 manifest.webmanifest。

  python3 make_apps.py

改壳时只改根目录的 index.html，再跑这个；生成的两份不要手改。图标各放在 <科目>/icons/
（icon-source.html 是原稿，用 Chrome 截 1024×1024，再缩成 512・192・180）。
每个 App 在主屏幕上是分开的：各自的令牌、阅读位置都只存在那个 App 里。
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
APPS = {
    'bjt': {'label': 'BJT', 'name': 'BJT renga'},
    'toeic': {'label': 'TOEIC', 'name': 'TOEIC renga'},
}
BG = '#F2F2EF'


def build(subj, a):
    t = (HERE / 'index.html').read_text(encoding='utf-8')
    label = a['label']
    R = [
        ('<!DOCTYPE html>\n',
         '<!DOCTYPE html>\n<!-- 这个文件由 ../make_apps.py 从 ../index.html 生成：改壳时改 ../index.html，再跑 python3 make_apps.py -->\n'),
        ('<title>簿記</title>', f'<title>{label}</title>'),
        ('content="renga 的簿記讲义：', f'content="renga 的{label}讲义：'),
        ('<meta name="apple-mobile-web-app-title" content="簿記">', f'<meta name="apple-mobile-web-app-title" content="{label}">'),
        ('<script>\n\'use strict\';',
         "<script>window.RENGA_CFG=Object.assign({subject:'%s',label:'%s'},window.RENGA_CFG||{});</script>\n<script>\n'use strict';" % (subj, label)),
    ]
    for old, new in R:
        if t.count(old) != 1:
            sys.exit(f'index.html 里找不到（或不止一处）：{old[:50]!r}（壳改过了？改这个脚本）')
        t = t.replace(old, new)
    h1 = '<h1><img src="icons/icon-192.png" alt="">簿記</h1>'
    if t.count(h1) != 2:
        sys.exit('index.html 里的两个标题（h1）变了：改这个脚本')
    t = t.replace(h1, f'<h1><img src="icons/icon-192.png" alt="">{label}</h1>')
    if '簿記' in t.replace("label:'簿記'", ''):
        sys.exit(f'{subj}：生成的壳里还有「簿記」：改这个脚本')
    d = HERE / subj
    for f in ('icons/apple-touch-icon.png', 'icons/icon-192.png', 'icons/icon-512.png'):
        if not (d / f).exists():
            sys.exit(f'{subj}/{f} 还没有：先做图标')
    (d / 'index.html').write_text(t, encoding='utf-8')
    man = {
        'name': a['name'], 'short_name': label, 'start_url': './', 'scope': './', 'display': 'standalone',
        'background_color': BG, 'theme_color': BG,
        'icons': [{'src': 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                  {'src': 'icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png'}],
    }
    (d / 'manifest.webmanifest').write_text(json.dumps(man, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{subj}/index.html・{subj}/manifest.webmanifest')


if __name__ == '__main__':
    for s, a in APPS.items():
        build(s, a)
