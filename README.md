# 抽選ノート｜限定品・新作ホビーの抽選＆再販カレンダー

限定品・新作ホビー（ポケカ／ガンプラ／スニーカー／福袋）の抽選情報を、
「応募締切」だけでなく **結果発表日・購入期限・必要な本人確認** までまとめる静的サイトです。
1ページのHTML＋CSS＋JSのみで動き、外部CDN・Webフォントは使っていません。

- 公開先（GitHub Pages）: https://kikushima47.github.io/chusen-note/
- 確認時点: 2026年12月2日 21:40（各カード・記事に確認日時を表示）

## ファイル構成

```
index.html                     トップ（抽選一覧・比較表・必要なもの早見表・新着記事）
articles/
  2026-12-02-lottery-summary.html   初回まとめ記事（7件）
about.html                     サイトについて・編集方針
privacy.html                   プライバシーポリシー（AdSense向け）
terms.html                     利用規約・免責事項
contact.html                   お問い合わせ案内
404.html                       404ページ
assets/css/site.css            共通スタイル
assets/js/site.js              残り時間バッジ・絞り込み・並び替え
assets/img/ogp.png             OGP画像（1200×630）
data/lotteries.json            抽選データ（1件=1オブジェクト）
tools/build.py                 トップページ／固定ページの生成スクリプト
tools/pages/*.html             各ページの本文（<main> の中身）
tools/ogp.html                 OGP画像の元HTML
robots.txt / sitemap.xml
```

## 更新のしかた

1. `data/lotteries.json` に抽選を追記・更新する
   - 必須: `id / shop / shop_url / entry_url / category / title / apply_start / apply_end / verified_at`
   - `category` は `pokemon-card` `onepiece-card` `gunpla` `sneaker` `fukubukuro` のいずれか
   - 公式で確認できない日時・価格は `null` にし、記事では「未発表」と書く
2. 表示用の文言（価格の表記、結果発表の補足、必要なもの、ひとこと注意）は
   `tools/build.py` の `DETAIL` に追記する
3. 生成する

```bash
python3 tools/build.py
```

`index.html`・固定ページ・`sitemap.xml` が再生成されます。
記事（`tools/pages/articles/…`）を追加したときは `build.py` の `pages` リストに1行足してください。

## 公開（GitHub Pages）

- リポジトリの Settings → Pages → Source: `Deploy from a branch` / Branch: `main` / `/ (root)`
- 独自ドメインに移すときは、次の3か所のURLを差し替えてから再生成する
  - `tools/build.py` の `BASE_URL`
  - `robots.txt` の `Sitemap:`
  - Search Console の登録URL
- `.nojekyll` を置いているため、そのままの構成で配信されます

## 運用メモ

- 商品画像・店舗ロゴは転載しない（自作のカード・図解のみ）
- AdSense 審査の申請時点では広告枠は空のまま（`.ad-slot` のプレースホルダー）
- 表現ルール: 「差益」「転売で稼ぐ」「必ず当たる」は使わない。当選率・倍率は書かない
- 二次情報しかない日時は載せない（誤情報がこのジャンル最大のリスク）
