#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抽選ノート — 静的サイト生成スクリプト

  python3 tools/build.py

・data/lotteries.json を読み、トップページ（index.html）の
  ヒーロー／抽選カード／比較表／必要なもの早見表／サイドバーを生成する
・tools/pages/*.html の断片（<main> の中身）を共通ヘッダー・フッターで包んで
  articles/ や固定ページとして書き出す
・sitemap.xml もここで更新する

抽選データを更新したら、このスクリプトを実行するだけでサイト全体が揃う。
"""
import json
import os
import re
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JST = timezone(timedelta(hours=9))
NOW = datetime.now(JST)
SITE = "抽選ノート"
SITE_SUB = "限定品・新作ホビーの抽選＆再販カレンダー"
BASE_URL = "https://kikushima47.github.io/chusen-note/"
WDAYS = "月火水木金土日"

# 公式で確認した最終確認日時（データの verified_at から採る）
def load_data():
    with open(os.path.join(ROOT, "data", "lotteries.json"), encoding="utf-8") as f:
        return json.load(f)


DATA = load_data()
ITEMS = DATA["lotteries"]
VERIFIED = datetime.fromisoformat(DATA["generated_at"]).astimezone(JST)

# ---------------------------------------------------------------
# 表示用の補助データ（JSON に持たせていない「読みやすさ」の部分）
#   price      : カード・表に出す価格表記
#   price_min  : 並び替え用（最安値）
#   result     : 結果発表の表記（result_at が複数・未発表のものを補う）
#   purchase   : 購入期限の表記（購入開始日があるもの・未定のものを補う）
#   receipt    : 受け取り方法
#   short      : 短い商品名（ヒーロー・サイドバー用）
#   need       : 必要なもの（短いチップ表記）
#   note       : カードに出す「ひとこと注意」
# ---------------------------------------------------------------
DETAIL = {
    "atmos-salomon-20261209": dict(
        short="SALOMON XA PRO 3D × SOULGOODS",
        price="23,100円", price_min=23100,
        result="12/11(金) 10:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/11〜12/16）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/4 0:00に受付開始。当選メールは届かず、マイページの抽選応募履歴で確認します。",
    ),
    "atmos-merrell-20261210": dict(
        short="MERRELL MOAB 3 GTX（Foxtail Camo）",
        price="26,400円", price_min=26400,
        result="12/12(土) 9:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/12〜12/17）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="日本国内500足限定のMERRELL初コラボ。締切は12/10 8:59です。",
    ),
    "atmos-keen-20261210": dict(
        short="KEEN UNEEK Chukka WK",
        price="28,600円", price_min=28600,
        result="12/11(金) 9:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/11〜12/18）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="ミュール型のUNEEK。12/3に受付が始まり、締切は12/10 8:59です。",
    ),
    "atmos-converse-ox-20261210": dict(
        short="CONVERSE ALL STAR LGCY OX",
        price="13,750円", price_min=13750,
        result="12/11(金) 0:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/11〜12/18）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="締切は12/10 8:59。当選発表は12/11の0時なので、11日の朝に履歴を確認します。",
    ),
    "atmos-converse-hi-20261210": dict(
        short="CONVERSE ALL STAR LGCY LE HI",
        price="23,650円", price_min=23650,
        result="12/11(金) 0:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/11〜12/18）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="ハイカットのLGCY LE HI。OXと同じ締切・同じ発表日です。",
    ),
    "atmos-nb990-20261210": dict(
        short="New Balance U990BK7",
        price="49,500円", price_min=49500,
        result="12/11(金) 10:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/11〜12/18）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/4 12:00に受付開始。990v7のブラックでMade in USA、49,500円です。",
    ),
    "atmos-asics-20261217": dict(
        short="asics GEL-TOKYO（atmos別注）",
        price="24,970円", price_min=24970,
        result="12/18(金) 10:00", purchase="発売日 12/18(金)から順次発送",
        receipt="自宅発送（12/18〜12/25）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/4 15:00に受付開始、締切は12/17 8:59と長め。BLACK・MOCHA・SLATE・DUSTED BROWNの4色です。",
    ),
    "pbandai-op17-20261216": dict(
        short="ワンピカード「世界最強の戦士」BOX（再抽選）",
        price="5,760円", price_min=5760,
        result="12月中旬（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年1月）",
        need=["プレバン会員", "4次落選者・未購入者"],
        note="4次の落選者で、まだ買えていない人だけが応募できます。1BOX 5,760円・1人1個まで。",
    ),
    "tamashii-20270103": dict(
        short="METAL BUILD ガンダムキュリオス（2次）",
        price="38,500円", price_min=38500,
        result="2027年1月上旬（未発表）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年7月）",
        need=["プレミアムバンダイ会員"],
        note="1次（2027年6月発送分）を購入した人は応募できません。締切は2027年1月3日と長期です。",
    ),
    "atmos-20261209": dict(
        short="New Balance U189043B",
        price="29,150円", price_min=29150,
        result="12/10(木) 0:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/10〜12/17）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/3 10:00に受付開始。当選メールは届かず、マイページの抽選応募履歴で確認します。",
    ),
    "atmos-20261211": dict(
        short="NIKE MIND 001 / 002",
        price="14,300円／22,330円", price_min=14300,
        result="12/12(土) 9:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/12〜12/17）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="MIND 001の一部カラー（hq4307-001/201）は12/4 8:59締切・12/5 9:00発表と2回に分かれています。",
    ),
    "dmm-20261208": dict(
        short="クリスマスホビー抽選（OP-18 ほか）",
        price="商品ページ参照", price_min=None,
        result="12/10(木)から4日以内にメール", purchase="当選メールに記載の期限",
        receipt="オンライン購入",
        need=["クレジットカード決済のみ"],
        note="1商品につき1人1点まで。申し込み後のキャンセルはできません。",
    ),
    "atmos-20261210": dict(
        short='AIR JORDAN 11 RETRO OG "Space Jam"',
        price="35,200円", price_min=35200,
        result="12/12(土) 9:00", purchase="発売日 12/12(土)から発送",
        receipt="自宅発送（12/12〜12/17）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="当選メールは届きません。マイページの「抽選応募履歴」で結果を確認します。",
    ),
    "edion-20261220": dict(
        short="エンタメ福袋 全7種",
        price="13,530〜35,800円", price_min=13530,
        result="12/25(金)（SMSのみ）", purchase="12/25(金)〜12/27(日) 23:59",
        receipt="自宅発送（2027年1月3日以降）",
        need=["エディオン会員", "5,000円以上の購入履歴", "SMS認証"],
        note="当選連絡はSMSのみ。転売目的・複数応募と判断されると全応募が無効になります。",
    ),
    "atmos-super7-20261210": dict(
        short="SUPER7 Peanuts スヌーピー（Puffy Coat）",
        price="49,500円", price_min=49500,
        result="12/11(金) 9:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/11〜12/18）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/5 10:00に受付開始。全高約30.5cmのSuperSizeビニールフィギュアで、atmos限定です。",
    ),
    "atmos-kayano-20261211": dict(
        short="asics GEL-KAYANO 12.1 INVINCIBLE MADNESS",
        price="33,000円", price_min=33000,
        result="12/12(土) 0:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/12〜12/19）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/5 10:00に受付開始。INVINCIBLE・MADNESSとの3者コラボ第2弾で、当選発表は深夜0:00です。",
    ),
    "amiami-20261208": dict(
        short="あみあみ ポケカ再販6種",
        price="5,400〜10,800円", price_min=5400,
        result="12/10(木) 当選メール", purchase="メール記載の期限に注文",
        receipt="自宅発送",
        need=["あみあみ会員", "メルマガ購読"],
        note="1商品1個まで。5,000円以上の購入履歴があると優先されます。締切は12/8 13:59です。",
    ),
    "atmos-puma-20261209": dict(
        short="PUMA × A$AP ROCKY Straycat V6",
        price="33,000円", price_min=33000,
        result="12/10(木) 0:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/10〜12/17）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/7 0:00に受付開始。当選メールは届かず、マイページの抽選応募履歴で確認します。",
    ),
    "aeon-20261209": dict(
        short="イオン ポケカ再販3点（イオンカード限定）",
        price="商品ページ参照", price_min=None,
        result="12/14(月) 12:00", purchase="12/14 12:00〜12/15 23:59",
        receipt="自宅発送（12/28以降・1点ごと送料550円）",
        need=["イオンスタイル会員", "イオンカード（同一名義）"],
        note="イオンカードを持っている人だけが応募できます。受付は12/8 11:00からです。",
    ),
    "gangi-20261209": dict(
        short="ガンギ HOBBYSHOP「ステラミラクル」",
        price="4,200円＋送料", price_min=4200,
        result="締切後に当選メール", purchase="当選メールの専用ページで注文",
        receipt="自宅発送",
        need=["ガンギ会員", "Xフォロー＋リポスト"],
        note="会員＋公式Xのフォローとリポストが条件。締切は12/9 23:59です。",
    ),
    "pbandai-op18-20261210": dict(
        short="ワンピカード「神の支配」BOX（2次）",
        price="5,760円", price_min=5760,
        result="12月中旬（未発表）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年1月）",
        need=["プレバン会員", "本商品の未購入者"],
        note="すでにプレバンで買った人は応募できません。1BOX 5,760円・1人1個まで。",
    ),
    "famima-eb06-20261210": dict(
        short="ワンピカード「EAST BLUE」BOX（ファミマ受取）",
        price="5,760円", price_min=5760,
        result="12/14(月)（当選メール）", purchase="受取 2027/2/6〜2/19",
        receipt="ファミリーマート店舗受取",
        need=["ファミマオンライン会員", "メルマガ会員"],
        note="メルマガ会員だけが応募できます。受け取りは2027年2月で、期限を過ぎると代金は戻りません。",
    ),
    "mita-aj11-20261210": dict(
        short='AIR JORDAN 11 “Space Jam”（mita）',
        price="35,200円（GS 28,600円〜）", price_min=35200,
        result="12/12(土) 9:00", purchase="受取 12/12 10:00〜12/14 19:30",
        receipt="店頭または通販（代引・送料500円）",
        need=["日本国内在住", "1人1回"],
        note="デジタル抽選は12/10 19:00まで。店頭抽選との重複応募はできません。",
    ),
    "tsurumai-mgjin-20261210": dict(
        short="MG 1/100 モビルジン（ツルマイ模型）",
        price="4,730円", price_min=4730,
        result="締切後に当選メール", purchase="購入URLの有効期限に注意",
        receipt="通販（当選メールのURLから）",
        need=["ツルマイ模型の会員"],
        note="会員限定の抽選。同一住所・電話番号からの応募は無効です。締切は12/10 14:00です。",
    ),
    "atmos-adistar-20261210": dict(
        short="adidas ADISTAR JELLYFISH（BROWN PACK）",
        price="49,500円", price_min=49500,
        result="12/11(金) 10:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/11〜12/18）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="アースカラーの2カラー展開。12/1 10:00に受付が始まり、締切は12/10 8:59です。",
    ),
    "atmos-puma247-20261211": dict(
        short="PUMA × 247 BY REPRESENT",
        price="36,300円", price_min=36300,
        result="12/12(土) 19:00", purchase="発売日から順次発送",
        receipt="自宅発送（12/13〜12/20）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/7 19:00に受付開始。締切は12/11 8:59、発表は12/12の19:00です。",
    ),
    "atmos-nb991-20261216": dict(
        short="New Balance M991LK1",
        price="46,200円", price_min=46200,
        result="12/17(木) 0:00", purchase="当選後の案内に従って発送",
        receipt="自宅発送",
        need=["atmos会員（無料）", "日本国内在住"],
        note="公式の抽選一覧に開始日の記載はなく、締切は12/16 8:59です。",
    ),
    "snkrs-aj11-20261212": dict(
        short='AIR JORDAN 11 “Space Jam”（SNKRS）',
        price="35,200円（GS 28,600円〜）", price_min=35200,
        result="DAN（抽選）", purchase="当選案内に従って購入",
        receipt="自宅発送",
        need=["Nikeアカウント（SNKRS）", "日本国内在住"],
        note="公式表記は「12/12 0:00より販売開始」、抽選受付は9:00〜9:30の案内。受付が30分だけなので前日までに準備を。",
    ),
    "dmm-bs-saihan-20261209": dict(
        short="DMM ガンプラ再販の抽選（4〜6月再生産分）",
        price="商品ページ参照", price_min=None,
        result="12/11(金)から4日以内", purchase="当選メールの期限までに注文",
        receipt="自宅発送",
        need=["DMMアカウント", "クレジットカード"],
        note="品薄キットだけが抽選。1商品1点までで、締切は12/9 15:00です。",
    ),
    "gundambase-entry-20261213": dict(
        short="ガンダムベース 入店事前抽選（12/18・19）",
        price="無料（入店の整理券）", price_min=None,
        result="当選者にメール", purchase="指定の時間に来店",
        receipt="店頭入店（購入権ではない）",
        need=["Apple ID／Googleアカウント", "身分証（マイナンバーカード等）"],
        note="商品の購入権ではなく入店の整理券。申込は12/13 23:59までです。",
    ),
    "tsutaya-tsukidate-20261208": dict(
        short="ポケカ「ハドウシーカー」（TSUTAYA築館店）",
        price="6,000円", price_min=6000,
        result="12/10(木)（LivePocket）", purchase="販売 12/12(土)〜12/13(日)",
        receipt="店頭購入（宮城県）",
        need=["LivePocket会員", "運転免許証／マイナンバーカード"],
        note="本日21:30締切。1人1BOXまでで、店頭受け取りのみです。",
    ),
    "pbandai-op16-20261214": dict(
        short="ワンピカード「決戦の刻」BOX（OP-16）",
        price="5,280円", price_min=5280,
        result="12月中旬（未発表）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年1月）",
        need=["プレバン会員"],
        note="12/8 12:00に受付開始。1BOX 5,280円・1人1個までで、締切は12/14 23:00です。",
    ),
    "buildersnote-saihan-20261214": dict(
        short="ガンプラ再販会議 秋 再販抽選会（5キット）",
        price="応募画面で確認", price_min=None,
        result="12/17(木) 予定（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年5月以降）",
        need=["ビルダーズノート会員", "クレジットカード"],
        note="アプリ「ビルダーズノート」から応募。選抜選挙の参加・投票で応募口数が増えます。",
    ),
    "tsutaya-kinshicho-30th-20261212": dict(
        short="ポケカ「30th CELEBRATION」BOX（TSUTAYA錦糸町）",
        price="7,200円", price_min=7200,
        result="12/14(月)（LivePocket）", purchase="購入 12/17 10:30〜12/20 21:00",
        receipt="店頭購入（東京都・錦糸町）",
        need=["LivePocket会員", "運転免許証／マイナンバーカード"],
        note="再入荷分の抽選。1人1箱までで、シュリンクを剥がして渡します。締切は12/12 21:00です。",
    ),
    "shimamura-park-pokeca-20261213": dict(
        short="しまむらパーク ポケカBOX5種",
        price="5,280〜7,150円", price_min=5280,
        result="12/14(月)（当選メール）", purchase="注文 12/14 12:00〜12/19 23:00",
        receipt="自宅配送のみ（12月下旬〜1月中旬）",
        need=["しまむらパーク会員", "アプリから応募"],
        note="30th CELEBRATION・ハドウシーカー・ストームエメラルダ・ニンジャスピナー・ムニキスゼロ。締切は12/13 23:00です。",
    ),
    "pbandai-suzuri-rg-20270104": dict(
        short="硯×GUNPLA RG ガンダムVer.2.0 墨入四宝一式",
        price="14,300円", price_min=14300,
        result="2027年1月上旬（未発表）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年2月）",
        need=["プレバン会員"],
        note="硯・墨・墨入れペン付きの限定セット。締切は2027年1月4日15:00、1人1個までです。",
    ),
    "rakutenbooks-pokeca-20261214": dict(
        short="楽天ブックス ポケカBOX7種",
        price="6,006〜7,216円", price_min=6006,
        result="12/25(金)10:00までにメール", purchase="購入 12/25 10:00〜12/29 23:59",
        receipt="自宅発送（12月下旬）",
        need=["楽天会員＋住所登録", "1世帯1名まで"],
        note="30th CELEBRATION・ハドウシーカーなど7商品。当選は1人1点まで、支払いはカードのみ。締切は12/14 9:59です。",
    ),
    "tsurumai-beyond-20261214": dict(
        short="HG RX-78-2 ガンダム [BEYOND GLOBAL]",
        price="2,200円", price_min=2200,
        result="締切後に当選メール", purchase="当選メールのURLから購入",
        receipt="通販（送料730円〜）",
        need=["ツルマイ模型の無料会員"],
        note="会員ログインが必須。同一住所・電話番号の重複応募は無効です。締切は12/14 14:00。",
    ),
    "tsurumai-murasame-20261217": dict(
        short="HG 1/144 ムラサメ改(初期生産型)",
        price="2,970円", price_min=2970,
        result="締切後に当選メール", purchase="当選メールのURLから購入",
        receipt="通販（送料730円〜）",
        need=["ツルマイ模型の無料会員"],
        note="12月19日発売の新キット。購入URLの有効期限を過ぎると当選が無効になります。締切は12/17 14:00。",
    ),
    "atmos-lilyachty-20261215": dict(
        short="Lil Yachty × NIKE US FORCE 1 MID",
        price="21,230円", price_min=21230,
        result="12/16(水) 9:00", purchase="発送時に決済（12/16〜12/21）",
        receipt="自宅発送（12/16〜12/21）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="リル・ヨッティとの3度目のコラボ。当選メールは届かず、マイページの応募履歴で確認します。",
    ),
    "atmos-adistar-jellyfish-20261215": dict(
        short="adidas PW ADISTAR JELLYFISH",
        price="49,500円", price_min=49500,
        result="12/16(水) 10:00", purchase="発送時に決済（12/16〜12/23）",
        receipt="自宅発送（12/16〜12/23）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/12 10:00に受付開始。49,500円なので、応募時の与信枠を確認しておくと安心です。",
    ),
    "atmos-aj4-20261217": dict(
        short="WMNS AIR JORDAN 4 RETRO",
        price="32,450円", price_min=32450,
        result="12/19(土) 9:00", purchase="発送時に決済（12/19〜12/24）",
        receipt="自宅発送（12/19〜12/24）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="ウィメンズモデル（ブラック×ラストピンク）。12/12 9:00に受付開始、締切は12/17 8:59です。",
    ),
    "tamashii-kuga-20270110": dict(
        short="S.H.Figuarts 仮面ライダークウガ 55th 4フォーム",
        price="8,800〜36,300円", price_min=8800,
        result="2027/1/13〜14（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年6月）",
        need=["プレバン会員"],
        note="TAMASHII NATION 2026の事後抽選。単品4種と4種セットで当選発表日が違います。",
    ),
    "ion-pokeca-20261216": dict(
        short="イオン ポケカ再販2種（イオンカード限定）",
        price="5,500円／7,194円", price_min=5500,
        result="12/23(水) 12:00頃（当選メール）", purchase="注文 12/23 12:00〜12/24 23:59",
        receipt="自宅発送（2027/1/15以降）",
        need=["イオンスタイル会員", "イオンカード（同一名義）"],
        note="イオンマーク付きカードがないと応募できません。締切は12/16 23:59と短めです。",
    ),
    "hbst-30th-20261217": dict(
        short="ポケカ「30th CELEBRATION」再販（ホビステ）",
        price="7,200円", price_min=7200,
        result="12/24(木)（LivePocket）", purchase="12/28〜2027/1/7 店頭",
        receipt="店頭購入（応募した店舗）",
        need=["LivePocket会員", "マイナンバーカード"],
        note="対象店舗から1店舗だけ応募できます。当選者は2BOXまで、シュリンクは外しての販売です。",
    ),
    "gundambase-item-20261220": dict(
        short="ガンダムベース渋谷 アイテム抽選（クリアカラー2点）",
        price="4,180円／6,930円", price_min=4180,
        result="12/21(月)より順次", purchase="12/26(土)・12/27(日) 店頭",
        receipt="店頭（渋谷店ピックアップカウンター）",
        need=["Apple ID／Googleアカウント", "身分証（提示の場合あり）"],
        note="入店抽選のシステムがアイテム抽選に対応。当選すれば入店と他の商品購入もできます。",
    ),
    "gundambase-entry-1225-20261220": dict(
        short="ガンダムベース 入店事前抽選（12/25・26）",
        price="無料（入店の整理券）", price_min=None,
        result="当選者にメール", purchase="指定の時間に来店",
        receipt="店頭入店（購入権ではない）",
        need=["Apple ID／Googleアカウント", "身分証（提示の場合あり）"],
        note="年末の入店分。無断キャンセルで30日間当選停止になるので、行けない場合は必ずキャンセルを。",
    ),
    "atmos-dtproto-20261224": dict(
        short="NIKE AIR DT PROTO '92",
        price="22,550円", price_min=22550,
        result="12/26(土) 9:00", purchase="発送 12/26(土)〜12/31(木)",
        receipt="自宅発送（12/26〜12/31）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/16 18:00に受付開始。当選メールは届かず、マイページの抽選応募履歴で確認します。",
    ),
    "hbst-hadou-20261220": dict(
        short="ポケカ「ハドウシーカー」再販（ホビステ）",
        price="6,000円", price_min=6000,
        result="12/25(金)（LivePocket）", purchase="12/28〜2027/1/7 店頭",
        receipt="店頭購入（応募した店舗）",
        need=["LivePocket会員", "マイナンバーカード"],
        note="対象店舗から1店舗だけ応募できます。当選者は2BOXまで、シュリンクは外しての販売です。",
    ),
    "hobbysearch-plamo-20261220": dict(
        short="ホビーサーチ プラモデル抽選（37点）",
        price="1,540〜12,540円", price_min=1540,
        result="公式に記載なし（当選者のみ）", purchase="当選案内から注文",
        receipt="通販（自宅発送）",
        need=["ホビーサーチ会員（無料）"],
        note="年末最後の再販抽選。FAZZ Ver.Kaなど37点を12/20 23:59まで、一世帯1点までです。",
    ),
    "atmos-aj4prm-20261224": dict(
        short="AIR JORDAN 4 RETRO OG PRM",
        price="52,030円", price_min=52030,
        result="12/26(土) 9:00", purchase="発送 12/26(土)〜12/31(木)",
        receipt="自宅発送（12/26〜12/31）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="12/18 19:00に受付開始。52,030円のOG PRMで、当選発表は26日9:00です。",
    ),
    "atmos-convict-kinnikuman-20261225": dict(
        short="CONVICT × atmos キン肉マン（ロビンマスク／ミート）",
        price="7,300円／10,500円", price_min=7300,
        result="12/26(土) 9:00", purchase="発送 12/26〜2027/1/6",
        receipt="自宅発送（12/26〜1/6）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="BLACK＆SILVERのatmos別注。締切は12/25 8:59で、商品ごとに応募先が分かれます。",
    ),
    "atmos-nb-lunar-20261230": dict(
        short="New Balance LUNAR NEW YEAR 2027 U18901XH",
        price="29,920円", price_min=29920,
        result="2027/1/1(金) 0:00", purchase="発送 2027/1/4〜1/11",
        receipt="自宅発送（2027/1/4〜1/11）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="2027年の干支「ひつじ」のLunar New Year。締切は12/30 8:59、発表は元日0時です。",
    ),
    "atmos-tekken-20261217": dict(
        short="TEKKEN 8 × NIKE「KING」コレクション",
        price="22,000円", price_min=22000,
        result="12/18(金) 9:00", purchase="発送時に決済（12/18〜12/23）",
        receipt="自宅発送（12/18〜12/23）",
        need=["atmos会員（無料）", "日本国内在住"],
        note="atmos限定の“King PE”とLow Poly“King”。トレーナーやジャケットも同時に抽選しています。",
    ),
    "snkrs-kylewilson-20261219": dict(
        short="Kyle Wilson × NIKE SB AIR MAX 95",
        price="24,200円", price_min=24200,
        result="SNKRSアプリ内（当選者のみ）", purchase="当選案内に従って購入",
        receipt="自宅発送",
        need=["Nikeアカウント（SNKRS）", "日本国内在住"],
        note="12/19 9:00からのSNKRS抽選（LEO）。受付は短時間で終わるので開始直後に申し込みます。",
    ),
    "pbandai-ua59bt-20261216": dict(
        short="UNION ARENA ウマ娘 プリティーダービー BOX",
        price="6,160円", price_min=6160,
        result="12月中旬（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年1月）",
        need=["プレバン会員"],
        note="1BOX（16パック）を1人1個まで。12/11発売の新弾の2027年1月発送分です。",
    ),
    "pbandai-fb12-20261217": dict(
        short="DBフュージョンワールド REACH THE GOD BOX",
        price="5,760円", price_min=5760,
        result="12月中旬（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年1月）",
        need=["プレバン会員"],
        note="FB12の2027年1月発送分。1BOXを1人1個までです。",
    ),
    "pbandai-eb05-20261220": dict(
        short="ワンピカード Heroines Edition vol.2（2次）",
        price="5,760円", price_min=5760,
        result="12月下旬（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年1月）",
        need=["プレバン会員", "本商品の未購入者"],
        note="プレバンでこの商品を買ったことがある人は応募できません。1BOX 1人1個まで。",
    ),
    "pbandai-eb06-20261221": dict(
        short="ワンピカード EAST BLUE BOX",
        price="5,760円", price_min=5760,
        result="12月下旬（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年1月）",
        need=["プレバン会員"],
        note="12/15 12:00に受付が始まったばかり。1BOX（24パック）を1人1個までです。",
    ),
    "pbandai-liberty-mg-20261221": dict(
        short="MG ガンダムリバティアストレイ レッドフレーム",
        price="8,250円", price_min=8250,
        result="12月下旬（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年1月）",
        need=["プレバン会員"],
        note="12/12に一般発売されたキットの抽選販売。締切は12/21の15時です。",
    ),
    "tsurumai-saihan-20261221": dict(
        short="ツルマイ模型 ガンプラ再販抽選（37点）",
        price="1,320〜12,540円", price_min=1320,
        result="締切後に当選メール", purchase="当選メールのURLから購入",
        receipt="通販（送料730円〜）",
        need=["ツルマイ模型の無料会員"],
        note="12/21 14:00締切（キットごとに締切が違います）。対象は37点まで増えました。",
    ),
    "namco-op18-20261222": dict(
        short="ワンピカード 神の支配 OP-18（店頭購入権）",
        price="240円／1パック（1BOX 5,760円）", price_min=240,
        result="12/25(金) 17:00頃（当選者のみ）", purchase="店頭 2027/1/3〜1/6（店舗の指定日時）",
        receipt="店頭（公式ショップ／デクスタ）",
        need=["ナムコパークス会員", "本人確認書類", "来店店舗・日時を選択"],
        note="1人1回・1店舗まで。1/3〜6の店舗指定日時に本人が来店して購入します（郵送なし）。",
    ),
    "aeon-eb06-20261223": dict(
        short="ワンピカード EAST BLUE【EB-06】24パックセット",
        price="5,232円（税込5,755.20円）", price_min=5232,
        result="2027/1/13(水) 12:00頃（当選メール）", purchase="注文 1/13 12:00〜1/14 23:59",
        receipt="自宅発送（2027/1/29以降）",
        need=["イオンスタイル会員", "イオンカード（同一名義）"],
        note="イオンマークのカードがないと応募できません。1人1回限り、1/29以降の出荷です。",
    ),
    "gangi-blackflame-20261223": dict(
        short="ガンギ ポケカ「黒炎の支配者」30パックBOX",
        price="5,400円＋送料", price_min=5400,
        result="締切後に当選メール", purchase="当選メールの専用ページで注文",
        receipt="自宅発送（送料別）",
        need=["ガンギ会員", "Xフォロー＋リポスト"],
        note="会員＋公式Xのフォローとリポストが条件。締切は12/23 23:59です。",
    ),
    "clabo-hiroshima-20261223": dict(
        short="カードラボ広島 ポケカ30th CELEBRATION",
        price="7,200円", price_min=7200,
        result="12/24〜25（XのDM）", purchase="12/26〜12/31 店頭",
        receipt="店頭購入（カードラボ広島店）",
        need=["Xアカウント（フォロー＋RP）", "顔写真付き本人確認書類"],
        note="当選DMはXに届きます。1BOX（20パック）まで・バラパックでのお渡し、店頭一般販売はありません。",
    ),
    "girafull-30th-20261223": dict(
        short="GIRAFULL各店 ポケカ30th CELEBRATION",
        price="7,200円", price_min=7200,
        result="12/25(金)までに当選通知", purchase="12/27〜12/29 店頭",
        receipt="店頭購入（応募した店舗）",
        need=["LivePocket会員", "写真付き身分証明書"],
        note="オタロード・なんば・京都・広島・名古屋大須の5店舗。お一人様1回、各店1回まで応募できます。",
    ),
    "tsurumai-20261224": dict(
        short="ツルマイ模型 再販抽選（32点）",
        price="1,320〜10,340円", price_min=1320,
        result="締切後に当選メール", purchase="当選メールのURLから購入",
        receipt="通販（送料730円〜）",
        need=["ツルマイ模型の無料会員"],
        note="12/24 14:00締切。HG スターゲイザー・MG サザビーVer.Ka・HG アビスなど32点です。",
    ),
    "pbandai-murasame-20261225": dict(
        short="HG 1/144 ムラサメ改(初期生産型)",
        price="2,970円", price_min=2970,
        result="12月下旬（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年1月）",
        need=["プレバン会員"],
        note="『SEED FREEDOM ZERO』のHGキット。1人1個まで、締切は12/25 15:59です。",
    ),
    "gundambase-fukubukuro-20261227": dict(
        short="ガンダムベース お楽しみ袋2027（アイテム抽選）",
        price="7,700円", price_min=7700,
        result="12/28(月)より順次", purchase="店頭 2027/1/1（店舗の指定時間）",
        receipt="店頭（福岡・新千歳・SIDE-F）",
        need=["Apple ID／Googleアカウント", "身分証（提示の場合あり）"],
        note="ガンプラ4個＋雑貨・ぬいぐるみの福袋。東京店は店頭販売のみで、1/1・1/2は入店抽選です。",
    ),
    "gundambase-entry-0101-20261227": dict(
        short="ガンダムベース 入店事前抽選（1/1・1/2・東京店）",
        price="無料（入店の整理券）", price_min=None,
        result="当選者にメール", purchase="指定の日時に来店",
        receipt="店頭入店（購入権ではない）",
        need=["Apple ID／Googleアカウント", "身分証（提示の場合あり）"],
        note="元日の東京店は終日事前抽選。申込は12/27 23:59までです。",
    ),
    "gangi-rg-sazabi-20270103": dict(
        short="ガンギ RG 1/144 サザビー",
        price="4,950円＋送料", price_min=4950,
        result="締切後に当選メール", purchase="当選メールの専用ページで注文",
        receipt="自宅発送（送料別）",
        need=["ガンギ会員", "Xフォロー＋リポスト"],
        note="12/22から受付開始。会員＋公式Xのフォローとリポストが条件です。",
    ),
    "tamashii-rising-20270110": dict(
        short="S.H.Figuarts クウガ ライジングマイティ 55th",
        price="9,900円", price_min=9900,
        result="2027年1月中旬（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年7月）",
        need=["プレバン会員"],
        note="12/18 16:00から全員抽選販売。2027年7月発送予定、1/10 23:00までです。",
    ),
    "tamashii-beatchaser-20270110": dict(
        short="S.H.Figuarts ビートチェイサー2000 55th",
        price="9,900円", price_min=9900,
        result="2027年1月中旬（当選者のみ）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年8月）",
        need=["プレバン会員"],
        note="12/18 16:00から全員抽選販売。2027年8月発送予定、1/10 23:00までです。",
    ),
    "megatre-figures-20270104": dict(
        short="メガトレショップ フィギュア15商品（アウトレット）",
        price="7,480〜39,160円", price_min=7480,
        result="2027年1月上旬（未発表）", purchase="当選案内に従って注文",
        receipt="自宅発送（2027年1月）",
        need=["プレバン会員"],
        note="G.E.M. RUN!RUN!RUN! 8商品など15商品。アウトレット品で箱の傷・凹みの交換は不可です。",
    ),
    "gangi-lostabyss-20270105": dict(
        short="ガンギ ポケカ「ロストアビス」30パックBOX",
        price="4,950円＋送料", price_min=4950,
        result="締切後に当選メール", purchase="当選メールの専用ページで注文",
        receipt="自宅発送（送料別）",
        need=["ガンギ会員", "Xフォロー＋リポスト"],
        note="12/24から受付開始。会員＋公式Xのフォローとリポストが条件です。",
    ),
    "gangi-jagudoga-20270104": dict(
        short="ガンギ HGUC ヤクト・ドーガ クェス・エア専用機",
        price="2,860円＋送料", price_min=2860,
        result="締切後に当選メール", purchase="当選メールの専用ページで注文",
        receipt="自宅発送（送料別）",
        need=["ガンギ会員", "Xフォロー＋リポスト"],
        note="12/23から受付開始。1人1個まで、締切は1/4 23:59です。",
    ),
    "gangi-sao10th-20261224": dict(
        short="ガンギ ヴァイス SAO 10th Anniversary BOX",
        price="7,040円＋送料", price_min=7040,
        result="締切後に当選メール", purchase="当選メールの専用ページで注文",
        receipt="自宅発送（送料別）",
        need=["ガンギ会員", "Xフォロー＋リポスト"],
        note="12/18から受付。16パック入りBOX、締切は今日12/24 23:59です。",
    ),
    "fullcomp-30th-20270103": dict(
        short="フルコンプ8店舗 ポケカ30th CELEBRATION",
        price="7,200円", price_min=7200,
        result="1/6(水)〜1/8(金)（LivePocket）", purchase="店頭 2027/1/14〜1/17 閉店まで",
        receipt="店頭購入（応募した店舗）",
        need=["LivePocket会員", "プレイヤーズクラブID", "マイナンバーカード（実物）"],
        note="1人1回・1店舗のみ。購入には実物のマイナンバーカードが必須です。",
    ),
    "aeon-style-storm-20261225": dict(
        short="イオン ポケカ「ストームエメラルダ」60パックセット",
        price="11,946円", price_min=11946,
        result="2027/1/13(水) 12:00頃（当選メール）", purchase="1/13 12:00〜1/14 23:59",
        receipt="自宅発送（2027/1/29以降）",
        need=["イオンスタイル会員", "イオンカード（同一名義）"],
        note="12/24 11:00に受付開始。2BOX分・お一人さま1点限りです。",
    ),
    "snkrs-kobe6-coals-20261225": dict(
        short="Nike Kobe 6 Protro “Black and Venom Green”",
        price="26,950円（GS 14,850円）", price_min=26950,
        result="SNKRSアプリ内（当選者のみ）", purchase="当選案内に従って購入",
        receipt="自宅発送",
        need=["Nikeアカウント（SNKRS）", "日本国内在住"],
        note="受付は12/25 9:00〜9:10の10分間だけ。DANの完全抽選です。",
    ),
    "dmmyca-fukubukuro-20261224": dict(
        short="DMMマイカ 2027新春 ポケカ福袋",
        price="13,000円", price_min=13000,
        result="12/25(金)中（当選メール）", purchase="12/25〜12/27 23:59",
        receipt="自宅発送",
        need=["DMMマイカ会員", "5,000円以上の購入履歴"],
        note="30名限定。30th CELEBRATIONとストームエメラルダ各1BOX＋シールド3点です。",
    ),
    "cardlabo-30th-20261224": dict(
        short="カードラボ4店舗 ポケカ30th CELEBRATION",
        price="7,200円", price_min=7200,
        result="12/25(金)（XのDM）", purchase="店頭 12/25〜12/31（3店は12/26〜）",
        receipt="店頭購入（応募した店舗）",
        need=["Xアカウント（フォロー＋RP）", "顔写真付き本人確認書類"],
        note="天王寺・博多マルイ・福岡天神・姫路の4店舗。バラパックでのお渡しです。",
    ),
    "kiddyland-30th-20261224": dict(
        short="キデイランド2店 ポケカ30th CELEBRATION",
        price="7,200円（20パック）", price_min=7200,
        result="12/25〜12/30 18:00頃（メール）", purchase="店頭 2027/1/3〜1/5",
        receipt="店頭購入（応募した店舗）",
        need=["LivePocket会員", "身分証（購入時）"],
        note="吉祥寺店・二子玉川店。1人1回、当選で20パックを購入できます。",
    ),
    "tsutaya-azkonan-30th-20261226": dict(
        short="TSUTAYA AZ岡南店 ポケカ30th CELEBRATION",
        price="7,200円", price_min=7200,
        result="12/27(日)（当選メール）", purchase="店頭 12/31 9:00〜1/4 24:00",
        receipt="店頭購入（TSUTAYA AZ岡南店）",
        need=["LivePocket会員", "顔写真付き身分証"],
        note="岡山県の店舗。レジで外箱を開封しパックのみ渡します。",
    ),
    "tamtam-okayama-alice-20261224": dict(
        short="タムタム岡山店 30MP アリス（メイド）",
        price="6,050円", price_min=6050,
        result="12/25までに発表", purchase="店頭 12/26 閉店20時まで",
        receipt="店頭（タムタム岡山店）",
        need=["タムカ会員", "店頭で申込"],
        note="店頭受付のみ・上限到達で終了。今日12/24までの受付です。",
    ),
    "cardbox-hiroshima-30th-20261224": dict(
        short="カードボックス広島店 ポケカ30th CELEBRATION",
        price="7,200円", price_min=7200,
        result="12/25(金)（抽選ページ・通知なし）", purchase="店頭 12/26〜12/30 営業終了まで",
        receipt="店頭購入（カードボックス広島店）",
        need=["カードボックス会員カード", "本人確認書類"],
        note="1人1口の会員抽選。当選画面（スクショ不可）と会員カードが必要です。",
    ),
    "tsurumai-20270114": dict(
        short="ツルマイ模型 ガンプラ再販抽選（スサノオ・ヘリックス・マスラオ・ズゴック・ヴァサーゴ）",
        price="1,650〜3,960円", price_min=1650,
        result="締切後に当選メール", purchase="当選メールの購入URLから注文",
        receipt="通販（自宅発送）",
        need=["ツルマイ模型の無料会員"],
        note="受付は12/25 14:00〜1/14 14:00。抽選対象の一覧に HG マスラオ（1,650円）も加わりました。",
    ),
    "cardlabo-30th-20261226": dict(
        short="カードラボ3店 ポケカ30th CELEBRATION（大宮・池袋・水戸）",
        price="7,200円", price_min=7200,
        result="12/27(日)〜28(月)（XのDM）", purchase="店頭 12/28〜12/31（池袋は12/29〜）",
        receipt="店頭購入（応募した店舗）",
        need=["Xアカウント（フォロー＋RP）", "本人確認書類（購入時）"],
        note="大宮・池袋・水戸の3店舗。今日12/26 23:59締切、バラパックでのお渡しです。",
    ),
    "cardlabo-kofu-30th-20261227": dict(
        short="カードラボ甲府店 ポケカ30th CELEBRATION",
        price="7,200円", price_min=7200,
        result="12/28(月)（XのDM）", purchase="店頭 12/28〜12/31",
        receipt="店頭購入（カードラボ甲府店）",
        need=["Xアカウント（フォロー＋RP）", "本人確認書類"],
        note="20パック（1BOX分）まで。公式の表記は12/27まで（時刻の記載なし）です。",
    ),
    "cardbox-kyoto-30th-20261226": dict(
        short="カードボックス京都店 ポケカ30th CELEBRATION",
        price="7,200円", price_min=7200,
        result="12/26(土)（結果確認ページ・通知なし）", purchase="店頭 12/27 10:00〜12/31 18:00",
        receipt="店頭購入（カードボックス京都店）",
        need=["カードボックス会員カード", "本人確認書類", "当選画面（スクショ不可）"],
        note="今日12/26 20:00締切の会員抽選。購入は12/27 10:00からです。",
    ),
    "furuichi-atsuta-30th-20261226": dict(
        short="ふるいち イオンモール熱田店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="12/27(日)〜29(火)", purchase="店頭 12/30〜12/31 20:00",
        receipt="店頭購入（ふるいち イオンモール熱田店）",
        need=["ふるいちアプリ会員（一般・VIP）", "LivePocket会員", "顔写真付き本人確認書類"],
        note="本文21:00・受付欄21:01の表記。ゲスト会員は応募できません。",
    ),
    "furuichi-sendai-30th-20261226": dict(
        short="ふるいち 仙台泉大沢店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="12/27(日)〜28(月)", purchase="店頭 12/31（日付のみ）",
        receipt="店頭購入（ふるいち 仙台泉大沢店）",
        need=["LivePocket会員", "シリアルコード", "顔写真付き本人確認書類"],
        note="シリアルコードの入力が必要。購入は12/31(木)の1日だけです。",
    ),
    "furuichi-kofu-showa-30th-20261227": dict(
        short="ふるいち イオンモール甲府昭和店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="12/28(月)〜29(火)", purchase="店頭 2027/1/1〜1/3",
        receipt="店頭購入（ふるいち イオンモール甲府昭和店）",
        need=["LivePocket会員", "顔写真付き本人確認書類"],
        note="購入は2027年1月1日〜3日。当選後に未購入だと今後の抽選で不利になります。",
    ),
    "wellplayed-saidaiji-espeon-20261228": dict(
        short="ウェルプレイド西大寺 30th エーフィ・ブラッキー",
        price="6,200円", price_min=6200,
        result="12/31(木)予定", purchase="店頭 2027/1/1〜1/3 9:30〜21:00",
        receipt="店頭購入（天満屋ハピーズ西大寺モール店）",
        need=["店舗ポイントカード会員", "Xフォロー", "LivePocket会員", "本人確認書類＋会員証"],
        note="30thのプレミアムデッキセット エーフィ・ブラッキー。岡山県の店舗受け取りです。",
    ),
    "mint-kichijoji-newyear-20261228": dict(
        short="ミント吉祥寺店 30th／テラスタルフェスex 新春抽選",
        price="7,200円／5,500円", price_min=5500,
        result="12/29頃（当選メール）", purchase="店頭 2027/1/2〜1/4",
        receipt="店頭購入（ミント吉祥寺店・吉祥寺パルコ5F）",
        need=["Googleフォームで応募", "身分証明書", "当選メール"],
        note="30th CELEBRATIONかテラスタルフェスexを1点選んで応募。お一人様1回です。",
    ),
    "fukufuku-30th-20261227": dict(
        short="福福トレカ 通販店 ポケカ30th CELEBRATION",
        price="7,200円（定価）", price_min=7200,
        result="12/28(月)頃（抽選日）", purchase="12/31 23:59までに注文",
        receipt="自宅発送（送料別）",
        need=["会員ログイン", "購入履歴1回以上"],
        note="福福トレカのポケモンカード通販店で購入履歴がある人だけが応募できます。",
    ),
    "dmmyca-30th-20261229": dict(
        short="DMMマイカ ポケカ30th CELEBRATION【本人確認枠】",
        price="7,200円", price_min=7200,
        result="12/30(水)以降順次（当選者のみ）", purchase="2027/1/8 23:59まで（発送1/4以降）",
        receipt="自宅発送",
        need=["DMMマイカ会員", "本人確認（eKYC・マイナンバーカード）"],
        note="購入履歴の条件なし。応募とeKYC完了の両方を12/29 23:59までに済ませます。",
    ),
    "snkrs-corteiz-shox-20261230": dict(
        short="Nike Shox R419 x Corteiz “Black and University Red”",
        price="31,350円", price_min=31350,
        result="SNKRSアプリ内（当選者のみ）", purchase="当選案内に従って購入",
        receipt="自宅発送",
        need=["Nikeアカウント（SNKRS）", "日本国内在住"],
        note="12/30 9:00〜9:10の抽選との案内あり。正確な時刻はSNKRSアプリで確認してください。",
    ),
    "wondergoo-shinseido-ganryu-30th-20261229": dict(
        short="WonderGOO・新星堂・Ganryu ポケカ30th CELEBRATION",
        price="7,200円", price_min=7200,
        result="12/30(水) 12:00以降に抽選・当選者に15:00以降メール", purchase="店頭 2027/1/1〜1/3",
        receipt="店頭購入（応募した店舗）",
        need=["店頭の二次元コード", "顔写真付き本人確認書類"],
        note="対象店舗の店頭QRから応募。奥州水沢・瑞江・下瀬谷・名古屋大須のWonderGOOは対象外です。",
    ),
    "furuichi-funabashi-30th-20261229": dict(
        short="ふるいち イオンモール船橋店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="12/30(水)〜1/2(土)", purchase="店頭 2027/1/5〜1/8",
        receipt="店頭購入（ふるいち イオンモール船橋店）",
        need=["LivePocket会員", "顔写真付き本人確認書類"],
        note="今日12/29 21:00締切。シュリンクを外しての渡し、学生証・保険証は不可です。",
    ),
    "furuichi-ota-30th-20261229": dict(
        short="ふるいち イオンモール太田店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="12/30(水)〜12/31(木)", purchase="店頭 2027/1/4〜1/6",
        receipt="店頭購入（ふるいち イオンモール太田店）",
        need=["店頭QR（LivePocket）", "顔写真付き本人確認書類"],
        note="今日12/29 21:00締切。店頭のQRコードからの応募で、1人1回までです。",
    ),
    "trecapark-yokohama-30th-20261229": dict(
        short="トレカパーク横浜西口店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="12/30(水)〜12/31(木)", purchase="店頭 2027/1/3〜1/5",
        receipt="店頭購入（トレカパーク横浜西口店）",
        need=["LivePocket会員", "本人確認書類（5種の原本）"],
        note="今日12/29 21:00締切。現住所記載の顔写真付き身分証と当選QRが必要です。",
    ),
    "cardbox-shogatsu-fukubukuro-20261229": dict(
        short="カードボックス ポケカ正月福袋2027（12,000円）",
        price="12,000円", price_min=12000,
        result="12/31(木)（高槻・徳島は午前中）", purchase="店頭 2027/1/1〜1/5（現金）",
        receipt="店頭購入（応募した店舗）",
        need=["12/22までの会員", "店頭の抽選券", "本人確認書類"],
        note="高槻・玉島・イオンモール徳島・イオンモール高知の4店。封入は店舗により異なります。",
    ),
    "mintgames-shinsaibashi-30th-20261230": dict(
        short="MINT GAMES 心斎橋 30th／カードセット新春抽選",
        price="7,200円", price_min=7200,
        result="12/30(水)ごろ（当選者のみメール）", purchase="店頭 2027/1/2〜1/3",
        receipt="店頭購入（MINT GAMES 心斎橋アメリカ村店）",
        need=["Googleフォーム", "店舗Xのフォロー", "本人確認書類"],
        note="30th 1BOXとカードセット9種の2枠。締切は12/30 10:59です。",
    ),
    "hobbybase-30th-20261230": dict(
        short="HOBBY BASE オンライン ポケカ30th",
        price="7,200円＋送料700円", price_min=7200,
        result="12/31(木)（当選メール）", purchase="2027/1/6 23:59までに注文",
        receipt="自宅発送（送料700円）",
        need=["店舗会員登録", "30日以内の購入履歴"],
        note="新規OPEN記念。購入履歴（入金確認まで）が条件です。締切は12/30 23:59です。",
    ),
    "tcgdice-akihabara-30th-20261231": dict(
        short="トレカダイス秋葉原店 ポケカ30th（限定3名）",
        price="7,200円", price_min=7200,
        result="2027/1/1(金) 11:00（応募ページ）", purchase="店頭（現金のみ）",
        receipt="店頭受け取り（トレカダイス 秋葉原店）",
        need=["店舗Xのフォロー＋RP", "応募フォーム"],
        note="限定3BOX（3名様）。当落はDMではなく応募ページで確認します。",
    ),
    "cardbox-yokohama-honten-30th-20261231": dict(
        short="カードボックスヨコハマ本店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="2027/1/1(金)予定", purchase="店頭 2027/1/1〜1/5 営業終了まで",
        receipt="店頭購入（カードボックスヨコハマ本店）",
        need=["カードボックス会員カード", "本人確認書類", "当選画面（スクショ不可）"],
        note="お一人様1口の会員抽選。締切は12/31 21:59、通知はありません。",
    ),
    "cardbox-yokohama-nishiguchi-30th-20270103": dict(
        short="カードボックス横浜西口店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="2027/1/4(月)予定", purchase="店頭 2027/1/4〜1/11 営業終了まで",
        receipt="店頭購入（カードボックス横浜西口店）",
        need=["カードボックス会員カード", "本人確認書類", "当選画面（スクショ不可）"],
        note="お一人様1口。横浜西口店で購入できる人のみ応募できます。",
    ),
    "oretan-30th-20270103": dict(
        short="オレタン ポケカ30th（福岡天神・岡山本店・松山）",
        price="7,200円", price_min=7200,
        result="2027/1/5(火)予定（当選者のみ）", purchase="店頭 2027/1/8〜1/11",
        receipt="店頭購入（応募した店舗）",
        need=["オレモバ会員証（店頭で登録）"],
        note="お一人様1BOX。シュリンクとミシン目を外しての渡しです。締切は1/3 23:59。",
    ),
    "girafull-osaka-30th-20270103": dict(
        short="ジラフル大阪日本橋店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="2027/1/5(火)以降", purchase="店頭 2027/1/8〜1/12",
        receipt="店頭購入（ジラフル大阪日本橋店）",
        need=["LivePocket会員", "本人確認書類"],
        note="12/29 13:00に受付開始。締切は1/3 20:00、代理購入は不可です。",
    ),
    "surugaya-takatsuki-30th-20270103": dict(
        short="駿河屋 高槻トレカ館 ポケカ30th",
        price="7,200円", price_min=7200,
        result="2027/1/4(月)以降", purchase="店頭 2027/1/8 13:00〜1/11 18:59",
        receipt="店頭購入（駿河屋 高槻トレカ館）",
        need=["LivePocket会員", "本人確認書類"],
        note="1人1回・1BOX。購入期間は1/8 13:00〜1/11 18:59の店頭のみです。",
    ),
    "tierone-shibuya-hamamatsu-30th-20261231": dict(
        short="ティアワン 渋谷・浜松 ポケカ8商品抽選",
        price="5,400〜7,200円", price_min=5400,
        result="1/2(土)までにXのDM", purchase="店頭 2027/1/3〜1/5",
        receipt="店頭購入（渋谷店・浜松店の希望店舗）",
        need=["Googleフォームで応募", "マイナンバーカード（購入時）"],
        note="30th CELEBRATION・ストームエメラルダなど8商品から1BOXを選択。今日12/31 23:59締切です。",
    ),
    "plus-alpha-30th-20270101": dict(
        short="プラスアルファ ポケカ30th",
        price="7,200円", price_min=7200,
        result="1/1〜1/3にXのDM", purchase="店頭 〜2027/1/8 20:00",
        receipt="店頭購入（名古屋市名東区）",
        need=["店舗Xフォロー＋RP", "店頭購入できる方"],
        note="1人1BOXまで。シュリンクは開封しての販売です。締切は1/1 13:00。",
    ),
    "kabos-tsuruga-30th-20270103": dict(
        short="SuperKaBoS敦賀店 30th／ハドウシーカー",
        price="6,000円／7,200円", price_min=6000,
        result="2027/1/6〜7（結果確認ページ）", purchase="店頭 2027/1/8〜1/10 21:00",
        receipt="店頭購入（SuperKaBoS敦賀店）",
        need=["抽選ロトボックス（Web）", "顔写真付き本人確認書類"],
        note="30th CELEBRATIONかハドウシーカーのどちらか1BOXだけ応募。通知はありません。",
    ),
    "kabos-ninomiya-30th-20270103": dict(
        short="SuperKaBoS＋ゲオ二の宮本店 30th／ハドウシーカー",
        price="6,000円／7,200円", price_min=6000,
        result="2027/1/6夕方ごろ（結果確認ページ）", purchase="店頭 2027/1/8 営業終了まで",
        receipt="店頭購入（SuperKaBoS＋ゲオ 二の宮本店）",
        need=["抽選ロトボックス（Web）", "顔写真付き本人確認書類"],
        note="いずれか1商品・1BOX。1/8再販分の購入権で、同じ店の福袋抽選とは別の募集です。",
    ),
    "kirin-otaroad-30th-20270103": dict(
        short="KIRINオタロード店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="2027/1/5(火)以降", purchase="店頭 2027/1/8〜1/11",
        receipt="店頭購入（KIRINオタロード店・大阪日本橋）",
        need=["LivePocket会員", "本人確認書類（購入時）"],
        note="お一人様1回・1BOX。応募アカウント名と身分証が一致しない場合は無効です。",
    ),
    "furuichi-takanohara-30th-20270103": dict(
        short="ふるいち イオンモール高の原店 ポケカ30th",
        price="7,200円", price_min=7200,
        result="2027/1/4(月)〜5(火)", purchase="店頭 2027/1/8〜1/11",
        receipt="店頭購入（ふるいち イオンモール高の原店・京都府）",
        need=["LivePocket会員", "顔写真付き本人確認書類"],
        note="12/30 10:00に受付開始。シュリンクを外しての渡し、代理購入は不可です。",
    ),
    "fukufuku-30th-20270103": dict(
        short="福福トレカ 通販店 ポケカ30th（1/3締切）",
        price="7,200円（定価）", price_min=7200,
        result="2027/1/4(月)頃（抽選日）", purchase="2027/1/7 23:59までに注文",
        receipt="自宅発送（送料別）",
        need=["会員ログイン", "購入履歴1回以上"],
        note="同店で1回以上購入し発送完了した会員が対象。12/30以降の初回注文は間に合わない場合があります。",
    ),
    "tsutaya-tsukidate-30th-20270103": dict(
        short="TSUTAYA築館店 ポケカ30th（店頭QR）",
        price="7,200円（公式に価格記載なし）", price_min=7200,
        result="2027/1/6(水)（メール）", purchase="店頭 2027/1/9〜1/11",
        receipt="店頭購入（TSUTAYA築館店・宮城県栗原市）",
        need=["店頭QR（LivePocket）", "Vポイントカード＋本人確認書類"],
        note="応募は店頭のQRコードからのみ。有効なVポイントカードと運転免許証かマイナンバーカードが必要です。",
    ),
    "torecaocean-30th-20270104": dict(
        short="トレカオーシャン ポケカ30th",
        price="7,200円", price_min=7200,
        result="2027/1/5(火)予定（メール）", purchase="店頭 2027/1/8 14:00〜1/10",
        receipt="店頭購入（トレカオーシャン・千葉県市川市）",
        need=["LivePocket会員", "Xフォロー＋RP", "顔写真付き本人確認書類"],
        note="1人1回・1BOX。販売時にシュリンクを外します。店頭のみ（郵送なし）です。",
    ),
    "nakayoshi-kumegawa-30th-20270105": dict(
        short="トレカショップなかよし 久米川駅前 ポケカ30th",
        price="7,200円", price_min=7200,
        result="当選者へ個別連絡", purchase="店頭 2027/1/7〜1/14",
        receipt="店頭購入（トレカショップなかよし 久米川駅前）",
        need=["Xフォロー＋公式LINE", "リポスト＋いいね"],
        note="当選1名・1BOX。引用リポストで希望カードと #なかよし #久米川駅 を付けると当選率アップとの案内あり。",
    ),
    "rirai-30th-20270108": dict(
        short="カードゲームショップ りらい ポケカ30th（5パック）",
        price="5パック（価格の記載なし）", price_min=None,
        result="2027/1/9(土)（XのDM）", purchase="店頭 2027/1/9〜1/10",
        receipt="店頭受取（カードゲームショップ りらい・福島市）",
        need=["Xフォロー＋リポスト", "店頭受取できる方"],
        note="抽選対象は5パック。店頭で受け取れる人が対象です。",
    ),
    "cardbox-hiroshima-eb06-20270102": dict(
        short="カードボックス広島店 ワンピEB-06 予約権",
        price="5,760円", price_min=5760,
        result="2027/1/3(日)予定（結果確認ページ）", purchase="予約 1/4〜1/11 → 受取 1/30〜2/7",
        receipt="店頭購入（カードボックス広島店）",
        need=["カードボックス会員カード", "本人確認書類", "当選画面（スクショ不可）"],
        note="1人1BOXの予約権利。当選後は前金全額・現金で店頭予約し、1/30〜2/7に受け取ります。",
    ),
    "cardbox-osaka-eb06-20270111": dict(
        short="カードボックス オーサカ店 ワンピEB-06 予約権",
        price="5,760円", price_min=5760,
        result="2027/1/12(火)予定（結果確認ページ）", purchase="予約 1/12 11:00〜1/28 22:00",
        receipt="店頭購入（カードボックス オーサカ店）",
        need=["カードボックス会員カード", "本人確認書類", "当選画面（スクショ不可）"],
        note="1人1口の予約権利。当選後は前金全額・現金のみで店頭予約します。",
    ),
    "mugiwara-kumamoto-pcc-20270104": dict(
        short="麦わらストア熊本店 プレミアムカードコレクション",
        price="2,200円", price_min=2200,
        result="2027/1/5(火)〜7(木)予定", purchase="店頭 2027/1/11〜1/17",
        receipt="店頭購入（ONE PIECE 麦わらストア 熊本店）",
        need=["LivePocket会員", "顔写真付き身分証明書"],
        note="1月11日再入荷分の抽選。店頭の先着販売はなく、購入は本人が熊本店のみです。",
    ),
    "gangi-op01-romancedawn-20270106": dict(
        short="ガンギ ワンピ「ROMANCE DAWN」OP-01",
        price="4,752円＋送料", price_min=4752,
        result="締切後に当選メール", purchase="当選メールのページから注文",
        receipt="自宅発送（送料別）",
        need=["ガンギ会員", "Xフォロー＋RP"],
        note="お一人様1BOXまで。当選メール後に期日内の注文がないとキャンセルです。",
    ),
    "hokkoku-tatsunokuchi-fukubukuro-20270104": dict(
        short="北国書林 辰口店 ポケカ福袋2027（4種）",
        price="3,300〜33,000円", price_min=3300,
        result="2027/1/5(火)18:00頃", purchase="店頭 2027/1/5〜1/11",
        receipt="店頭購入（北国書林 辰口店）",
        need=["抽選ロトボックス（Web）"],
        note="3,300円（ミニ）・11,000円・16,500円・33,000円の4種。16,500円以上は30th CELEBRATION 1BOX入りです。",
    ),
    "cardshopex-fukubukuro-20270102": dict(
        short="カードショップEX ポケカ新春福袋（2,027円）",
        price="2,027円", price_min=2027,
        result="当選者へXのDM", purchase="店頭 2027/1/4〜1/17",
        receipt="店頭購入（カードショップEX・三重県四日市市）",
        need=["Xフォロー＋RP＋いいね"],
        note="10袋限定。締切は画像では1/2、本文では1/3と記載が異なるため早い1/2 23:59に合わせます。",
    ),
    "gundambase-entry-0108-20270103": dict(
        short="ガンダムベース 入店事前抽選（1/8〜1/14）",
        price="無料（入店の整理券）", price_min=None,
        result="当選者にメール", purchase="指定の日時に来店",
        receipt="店頭入店（購入権ではない）",
        need=["Apple ID／Googleアカウント", "身分証（提示の場合あり）"],
        note="渋谷は1/8〜1/14、名古屋・広島は1/8・9の入店分。申込は1/3 23:59まで、入店抽選であり購入権ではありません。",
    ),
    "itoyokado-30th-20270103": dict(
        short="イトーヨーカドー 30th CELEBRATION（最大20パック）",
        price="1パック360円・最大20パック", price_min=360,
        result="1月中旬（LivePocketメール）", purchase="1/22(金)〜1/24(日) 11:00〜19:00 店頭",
        receipt="店頭購入（応募した店舗）",
        need=["LivePocket会員", "顔写真付き身分証", "本人のみ（代理不可）"],
        note="6店舗に加えアリオ亀有・ららぽーと横浜の2店でも実施（2店はカードセットも対象）。1/3 23:59までです。",
    ),
    "otaichi-mie-30th-20270103": dict(
        short="お宝市番館三重本店 30th／ワンピ再入荷",
        price="告知参照", price_min=None,
        result="1/15(金) 17:00〜18:00 アプリクーポン", purchase="1/16(土)〜18(月) 店頭",
        receipt="店頭購入（三重県桑名市）",
        need=["お宝市番館アプリ会員", "本人来店"],
        note="ポケカ30thパック・カードセット全9種かワンピ3種から1つ。申込は1/3 23:00まで、アプリの抽選企画から。",
    ),
    "cardlabo-7shops-30th-20270104": dict(
        short="カードラボ7店舗 ポケカ30th CELEBRATION",
        price="7,200円（20パック）", price_min=7200,
        result="1/5(月)〜1/7(木)（岡山西口は〜1/8）XのDM", purchase="1/8(木)〜1/14(水)（岡山西口は1/9〜15）店頭",
        receipt="店頭購入（応募した店舗）",
        need=["Xフォロー＋リポスト", "顔写真付き本人確認書類（店舗による）"],
        note="7店舗が対象。小倉・福岡天神・大分・広島・岡山西口は1/1から、鹿児島・熊本は1/2からで、締切はすべて1/4 23:59です。",
    ),
    "cardlabo-ikebukuro-30th-20270103": dict(
        short="カードラボ池袋店 ポケカ30th CELEBRATION",
        price="7,200円（20パック）", price_min=7200,
        result="1/4(月)〜1/5(火) XのDM", purchase="1/6(水)〜1/10(日) 店頭",
        receipt="店頭購入（カードラボ 池袋店）",
        need=["Xフォロー＋リポスト", "身分証明書（提示の場合あり）"],
        note="受付は1/2〜1/3 23:59のみ。購入は1/6〜10、追加抽選・繰上げなしです。",
    ),
    "cardlabo-hakata-marui-30th-20270105": dict(
        short="カードラボ博多マルイ店 ポケカ30th CELEBRATION",
        price="7,200円（20パック）", price_min=7200,
        result="1/6(水)〜1/8(金) XのDM", purchase="1/9(土)〜1/15(金) 店頭",
        receipt="店頭購入（カードラボ 博多マルイ店）",
        need=["Xフォロー＋リポスト", "身分証明書（提示の場合あり）"],
        note="受付は1/2〜1/5 23:59。購入は1/9〜15、バラパック渡しで代理購入不可です。",
    ),
    "cardlabo-tennoji-30th-20270106": dict(
        short="カードラボ天王寺店 ポケカ30th CELEBRATION",
        price="7,200円（20パック）", price_min=7200,
        result="1/7(木)〜1/8(金) XのDM", purchase="1/9(土)〜1/17(日) 店頭",
        receipt="店頭購入（カードラボ 天王寺店）",
        need=["Xフォロー＋リポスト", "身分証明書（提示の場合あり）"],
        note="受付は1/2〜1/6 23:59。シュリンクと箱を外してのバラパック渡し、購入期間の延長はできません。",
    ),
    "kabos-geo-mikuni-wasse-30th-20270104": dict(
        short="SuperKaBoS＋ゲオ 三国・wasse店 30th／ハドウシーカー",
        price="6,000円／7,200円", price_min=6000,
        result="1/6(水)夕方（結果確認ページ）", purchase="三国1/8〜10・wasse1/9〜11 店頭",
        receipt="店頭購入（三国店・wasse店）",
        need=["ロトボックス（Web）", "本人確認書類（免許証・マイナカード・在留カード）"],
        note="いずれか1BOXを選択。受付は12/31から1/4 23:59、当選発表は1/6夕方で通知はありません。",
    ),
    "koikoi-30th-20270104": dict(
        short="こいこいトレカ ポケカ30th CELEBRATION",
        price="7,200円", price_min=7200,
        result="1/4(月) 当選者にDM", purchase="当選DMで案内",
        receipt="店頭購入",
        need=["Xフォロー＋いいね＋RP"],
        note="公式Xのフォロー＋いいね＋リポストで応募。締切は1/4 23:59、当選者はDMで連絡です。",
    ),
    "dmmyca-30th-newyear-20270107": dict(
        short="DMMマイカ ポケカ30th CELEBRATION【新春抽選】",
        price="7,200円＋送料", price_min=7200,
        result="1/8(金)以降順次（当選者のみメール）", purchase="当選案内に従って注文",
        receipt="自宅発送（1/8以降順次）",
        need=["DMMマイカ会員"],
        note="会員登録だけで応募できる新春抽選。12/29までの本人確認枠とは別で、締切は1/7 23:59です。",
    ),
    "hobbybase-30th-2nd-20270113": dict(
        short="HOBBY BASE ポケカ30th（OPEN記念 第2弾）",
        price="7,200円＋送料700円", price_min=7200,
        result="1/14(木)夕方（当選メール）", purchase="購入期限 1/20(水)",
        receipt="自宅発送（送料700円）",
        need=["店舗会員登録", "購入履歴（30日以内）", "Googleフォーム"],
        note="会員登録と購入履歴が必要。前回12/30締切分の第2弾で、締切は1/13 23:59です。",
    ),
    "joshin-30th-20270107": dict(
        short="ジョーシン各店 ポケカ30th CELEBRATION",
        price="1パック360円・最大20パック", price_min=360,
        result="1/9(土) 11:00 店頭掲示", purchase="1/9(土)11:00〜1/11(月) 店頭",
        receipt="店頭購入（応募した店舗）",
        need=["Joshinアプリ ゴールドスマイル以上", "店頭レジで本人申込"],
        note="受付は1/5 10:00から1/7 20:00まで。アプリランクがゴールドスマイル以上の人だけが応募できます。",
    ),
    "mrmax-onepiece-20270111": dict(
        short="MrMax ワンピカード3種（OP-16／OP-17／EB-05）",
        price="5,253円／5,755円", price_min=5253,
        result="1/19(火) 9:00頃 アプリ通知", purchase="1/19(火)〜1/31(日) 店頭",
        receipt="店頭購入（選んだ店舗）",
        need=["MrMaxアプリ会員", "3,000円以上（税別）の購入", "プッシュ通知を許可"],
        note="3商品共通で1人1回。期間中にアプリ提示で税別3,000円以上の買い物が必要です。",
    ),
    "aeonkyushu-eb06-20270110": dict(
        short="イオン九州 ワンピ EAST BLUE【EB-06】",
        price="1パック239円・24パックまで", price_min=239,
        result="1/29(金) 12:00頃 iAEON通知", purchase="1/30(土)〜2/3(水) 店頭",
        receipt="店頭購入（指定店舗の玩具コーナー）",
        need=["iAEONアプリ", "九州のイオン直営店"],
        note="1BOX（24パック）まで、応募は1人1回。クーポンはアプリ画面の提示が必要です。",
    ),
    "gundambase-osaka-preopen-20270111": dict(
        short="ガンダムベース大阪 プレオープン入店抽選（2/3）",
        price="無料（入店の整理券）", price_min=None,
        result="1/12(火)から順次案内", purchase="2/3(水) 13:00〜17:00 入店",
        receipt="店頭入店（ルクア サウス11階）",
        need=["Apple ID／Googleアカウント"],
        note="2/5のグランドオープンに先立つプレオープン。応募は1/5 18:00から1/11までです。",
    ),
    "hokkoku-tatsunokuchi-saihan-20270111": dict(
        short="北国書林辰口店 ポケカ再販各種（30th・ハドウシーカー）",
        price="6,000円〜7,200円", price_min=6000,
        result="1/15(金) 18:00ごろ（結果確認ページ）", purchase="店頭購入（石川県能美市）",
        receipt="店頭購入（北国書林 辰口店）",
        need=["ロトボックス（Web）", "本人確認書類"],
        note="受付は1/4 0:00から1/11 0:00まで。結果は1/15夕方で個別通知はありません。",
    ),
}

CATS = {
    "pokemon-card": ("ポケカ", "#cf4620", "#fdeae2"),
    "onepiece-card": ("ワンピカード", "#a02b32", "#fae9ea"),
    "gunpla": ("ガンプラ", "#2a5aa8", "#e8eff9"),
    "figure": ("フィギュア", "#5b4a8c", "#ece9f6"),
    "sneaker": ("スニーカー", "#1f7a5e", "#e3f2ec"),
    "fukubukuro": ("福袋", "#9c7418", "#fbf2d9"),
    "tcg-other": ("その他トレカ", "#6f5b3e", "#f4efe4"),
}

# サイドバー・カレンダーで使う短い店舗名
SHOP_SHORT = {
    "ゲオ": "ゲオ",
    "ホビーステーション": "ホビーステーション",
    "プレミアムバンダイ（ガンダムベースオンラインショップ）": "プレバン（ガンダムベース）",
    "プレミアムバンダイ": "プレミアムバンダイ",
    "魂ウェブ商店（プレミアムバンダイ）": "魂ウェブ商店",
    "ポケモンセンターオンライン": "ポケモンセンター",
    "DMM通販": "DMM通販",
    "atmos": "atmos",
    "エディオンネットショップ": "エディオン",
    "ホビーサーチ（プラモデル）": "ホビーサーチ",
    "エディオン": "エディオン（店頭）",
    "イトーヨーカドー": "イトーヨーカドー",
    "あみあみ（amiami.jp 通販本店）": "あみあみ",
    "イオンスタイルオンライン": "イオンスタイル",
    "ガンギ HOBBYSHOP": "ガンギ",
    "ファミマオンライン": "ファミマオンライン",
    "mita sneakers": "mita sneakers",
    "プレミアムバンダイ（バンダイカードショップ）": "プレバン（カードショップ）",
    "Nike SNKRS": "SNKRS",
    "THE GUNDAM BASE（ガンダムベース）": "ガンダムベース",
    "TSUTAYA築館店（宮城県）": "TSUTAYA築館店",
    "プレミアムバンダイ（ホビーオンラインショップ）": "プレバン（ホビー）",
    "ビルダーズノート（ガンダム公式アプリ）": "ビルダーズノート",
    "TSUTAYA TRADING CARD錦糸町": "TSUTAYA錦糸町",
    "しまむらパーク": "しまむらパーク",
    "楽天ブックス": "楽天ブックス",
    "ツルマイ模型": "ツルマイ模型",
    "カードラボ（広島店）": "カードラボ広島",
    "GIRAFULL（ジラフル）各店": "GIRAFULL",
    "ONE PIECEカードゲーム 公式ショップ／デクスタ": "公式ショップ・デクスタ",
    "THE GUNDAM BASE（福岡・新千歳・GUNDAM SIDE-F）": "ガンダムベース（福岡・新千歳・SIDE-F）",
    "メガトレショップ（プレミアムバンダイ支店）": "メガトレショップ",
    "フルコンプ（8店舗）": "フルコンプ8店舗",
    "キデイランド（吉祥寺店・二子玉川店）": "キデイランド",
    "TSUTAYA AZ岡南店（岡山県）": "TSUTAYA AZ岡南店",
    "ホビーショップタムタム岡山店": "タムタム岡山店",
    "カードボックス広島店": "カードボックス広島",
    "カードラボ（4店舗）": "カードラボ4店舗",
    "DMMマイカ": "DMMマイカ",
    "カードラボ（大宮店・池袋店・水戸店）": "カードラボ（大宮・池袋・水戸）",
    "カードラボ（甲府店）": "カードラボ甲府店",
    "カードボックス京都店": "カードボックス京都",
    "ふるいち イオンモール熱田店": "ふるいち熱田",
    "ふるいち イオンタウン仙台泉大沢店": "ふるいち仙台泉大沢",
    "ふるいち イオンモール甲府昭和店": "ふるいち甲府昭和",
    "ウェルプレイド 天満屋ハピーズ西大寺モール店（岡山県）": "ウェルプレイド西大寺",
    "ミント吉祥寺店（吉祥寺パルコ5F）": "ミント吉祥寺",
    "福福トレカ 通販店": "福福トレカ",
    "WonderGOO・新星堂・Ganryu各店": "WonderGOO・新星堂・Ganryu",
    "ふるいち イオンモール船橋店": "ふるいち船橋",
    "ふるいち イオンモール太田店": "ふるいち太田",
    "トレカパーク横浜西口店": "トレカパーク横浜西口",
    "カードボックス（高槻店・玉島店・イオンモール徳島店・イオンモール高知店）": "カードボックス（正月福袋）",
    "MINT GAMES 心斎橋アメリカ村店": "MINT GAMES心斎橋",
    "HOBBY BASE (R) オンライン": "HOBBY BASE",
    "トレカダイス 秋葉原店": "トレカダイス秋葉原",
    "カードボックスヨコハマ本店": "カードボックスヨコハマ本店",
    "カードボックス横浜西口店": "カードボックス横浜西口",
    "オレタン（福岡天神店・岡山本店・松山店）": "オレタン（福岡・岡山・松山）",
    "ジラフル大阪日本橋店": "ジラフル大阪日本橋",
    "駿河屋 高槻トレカ館": "駿河屋高槻トレカ館",
    "ティアワン 渋谷店・浜松店": "ティアワン渋谷・浜松",
    "ゲームショップ プラスアルファ": "プラスアルファ",
    "SuperKaBoS敦賀店": "SuperKaBoS敦賀",
    "SuperKaBoS＋ゲオ 二の宮本店": "SuperKaBoS二の宮",
    "KIRINオタロード店": "KIRINオタロード",
    "ふるいち イオンモール高の原店": "ふるいち高の原",
    "トレカオーシャン": "トレカオーシャン",
    "トレカショップなかよし 久米川駅前": "なかよし久米川",
    "カードゲームショップ りらい": "りらい",
    "カードボックス オーサカ店": "カードボックスオーサカ",
    "ONE PIECE 麦わらストア 熊本店": "麦わらストア熊本",
    "北国書林 辰口店（カードボックス）": "北国書林辰口店",
    "カードショップEX（三重県四日市市）": "カードショップEX",
    "THE GUNDAM BASE（渋谷・名古屋・広島）": "ガンダムベース（渋谷・名古屋・広島）",
    "イトーヨーカドー（8店舗）": "イトーヨーカドー",
    "お宝市番館 三重本店": "お宝市番館三重本店",
    "カードラボ（7店舗）": "カードラボ7店舗",
    "カードラボ（池袋店）": "カードラボ池袋店",
    "カードラボ（博多マルイ店）": "カードラボ博多マルイ",
    "カードラボ（天王寺店）": "カードラボ天王寺",
    "SuperKaBoS＋ゲオ 三国店・wasse店": "SuperKaBoS三国・wasse",
    "こいこいトレカ": "こいこいトレカ",
    "ジョーシン（各店）": "ジョーシン",
    "ミスターマックス（MrMax）": "ミスターマックス",
    "イオン九州": "イオン九州",
    "THE GUNDAM BASE OSAKA（プレオープン）": "ガンダムベース大阪",
}

# 比較表に出す「必要なもの」の短縮表記
NEED_TABLE = {
    "atmos-salomon-20261209": "atmos会員（無料）",
    "atmos-merrell-20261210": "atmos会員（無料）",
    "atmos-keen-20261210": "atmos会員（無料）",
    "atmos-converse-ox-20261210": "atmos会員（無料）",
    "atmos-converse-hi-20261210": "atmos会員（無料）",
    "atmos-nb990-20261210": "atmos会員（無料）",
    "atmos-asics-20261217": "atmos会員（無料）",
    "pbandai-op17-20261216": "プレバン会員／4次落選・未購入者のみ",
    "tamashii-20270103": "プレバン会員（バンダイナムコID）",
    "atmos-20261209": "atmos会員（無料）",
    "atmos-20261211": "atmos会員（無料）",
    "dmm-20261208": "クレジットカードのみ",
    "atmos-20261210": "atmos会員（無料）",
    "edion-20261220": "エディオン会員／5,000円の購入履歴",
    "atmos-super7-20261210": "atmos会員（無料）",
    "atmos-kayano-20261211": "atmos会員（無料）",
    "amiami-20261208": "あみあみ会員／メルマガ購読",
    "atmos-puma-20261209": "atmos会員（無料）",
    "aeon-20261209": "イオンスタイル会員／イオンカード",
    "gangi-20261209": "ガンギ会員／Xフォロー＋RP",
    "pbandai-op18-20261210": "プレバン会員／本商品の未購入者",
    "famima-eb06-20261210": "ファミマ会員／メルマガ会員",
    "mita-aj11-20261210": "日本国内在住／1人1回",
    "tsurumai-mgjin-20261210": "ツルマイ模型の会員（無料）",
    "atmos-adistar-20261210": "atmos会員（無料）",
    "atmos-puma247-20261211": "atmos会員（無料）",
    "atmos-nb991-20261216": "atmos会員（無料）",
    "snkrs-aj11-20261212": "Nikeアカウント（SNKRS）",
    "dmm-bs-saihan-20261209": "DMMアカウント／クレジットカード",
    "gundambase-entry-20261213": "Apple ID／Googleアカウント",
    "tsutaya-tsukidate-20261208": "LivePocket会員／本人確認",
    "pbandai-op16-20261214": "プレバン会員（バンダイナムコID）",
    "buildersnote-saihan-20261214": "ビルダーズノート会員／クレジットカード",
    "tsutaya-kinshicho-30th-20261212": "LivePocket会員／本人確認",
    "shimamura-park-pokeca-20261213": "しまむらパーク会員／アプリ応募",
    "pbandai-suzuri-rg-20270104": "プレバン会員（バンダイナムコID）",
    "rakutenbooks-pokeca-20261214": "楽天会員／住所登録・1世帯1名",
    "tsurumai-beyond-20261214": "ツルマイ模型の会員（無料）",
    "tsurumai-murasame-20261217": "ツルマイ模型の会員（無料）",
    "atmos-lilyachty-20261215": "atmos会員（無料）",
    "atmos-adistar-jellyfish-20261215": "atmos会員（無料）",
    "atmos-aj4-20261217": "atmos会員（無料）",
    "tamashii-kuga-20270110": "プレバン会員（バンダイナムコID）",
    "ion-pokeca-20261216": "イオンスタイル会員／イオンカード（同一名義）",
    "hbst-30th-20261217": "LivePocket会員／マイナンバーカード",
    "gundambase-item-20261220": "Apple ID／Googleアカウント",
    "gundambase-entry-1225-20261220": "Apple ID／Googleアカウント",
    "atmos-dtproto-20261224": "atmos会員（無料）",
    "atmos-tekken-20261217": "atmos会員（無料）",
    "snkrs-kylewilson-20261219": "Nikeアカウント（SNKRS）",
    "pbandai-ua59bt-20261216": "プレバン会員（バンダイナムコID）",
    "pbandai-fb12-20261217": "プレバン会員（バンダイナムコID）",
    "pbandai-eb05-20261220": "プレバン会員／本商品の未購入者",
    "pbandai-eb06-20261221": "プレバン会員（バンダイナムコID）",
    "pbandai-liberty-mg-20261221": "プレバン会員（バンダイナムコID）",
    "tsurumai-saihan-20261221": "ツルマイ模型の会員（無料）",
    "hbst-hadou-20261220": "LivePocket会員／マイナンバーカード",
    "hobbysearch-plamo-20261220": "ホビーサーチ会員（無料）",
    "atmos-aj4prm-20261224": "atmos会員（無料）",
    "atmos-convict-kinnikuman-20261225": "atmos会員（無料）",
    "atmos-nb-lunar-20261230": "atmos会員（無料）",
    "namco-op18-20261222": "ナムコパークス会員／本人確認書類",
    "aeon-eb06-20261223": "イオンスタイル会員／イオンカード（同一名義）",
    "gangi-blackflame-20261223": "ガンギ会員／Xフォロー＋RP",
    "clabo-hiroshima-20261223": "Xアカウント（フォロー＋RP）／本人確認",
    "girafull-30th-20261223": "LivePocket会員／身分証明書",
    "tsurumai-20261224": "ツルマイ模型の会員（無料）",
    "pbandai-murasame-20261225": "プレバン会員（バンダイナムコID）",
    "gundambase-fukubukuro-20261227": "Apple ID／Googleアカウント",
    "gundambase-entry-0101-20261227": "Apple ID／Googleアカウント",
    "gangi-rg-sazabi-20270103": "ガンギ会員／Xフォロー＋RP",
    "tamashii-rising-20270110": "プレバン会員（バンダイナムコID）",
    "tamashii-beatchaser-20270110": "プレバン会員（バンダイナムコID）",
    "megatre-figures-20270104": "プレバン会員（バンダイナムコID）",
    "gangi-lostabyss-20270105": "ガンギ会員／Xフォロー＋RP",
    "gangi-jagudoga-20270104": "ガンギ会員／Xフォロー＋RP",
    "gangi-sao10th-20261224": "ガンギ会員／Xフォロー＋RP",
    "fullcomp-30th-20270103": "LivePocket会員／プレイヤーズクラブID／マイナンバーカード",
    "aeon-style-storm-20261225": "イオンスタイル会員／イオンカード（同一名義）",
    "snkrs-kobe6-coals-20261225": "Nikeアカウント（SNKRS）",
    "dmmyca-fukubukuro-20261224": "DMMマイカ会員／5,000円以上の購入履歴",
    "cardlabo-30th-20261224": "Xアカウント（フォロー＋RP）／本人確認",
    "kiddyland-30th-20261224": "LivePocket会員／身分証（購入時）",
    "tsutaya-azkonan-30th-20261226": "LivePocket会員／写真付き身分証",
    "tamtam-okayama-alice-20261224": "タムカ会員／店頭で申込",
    "cardbox-hiroshima-30th-20261224": "カードボックス会員カード／本人確認",
    "tsurumai-20270114": "ツルマイ模型の無料会員",
    "cardlabo-30th-20261226": "Xアカウント（フォロー＋RP）／本人確認",
    "cardlabo-kofu-30th-20261227": "Xアカウント（フォロー＋RP）／本人確認",
    "cardbox-kyoto-30th-20261226": "カードボックス会員カード／本人確認",
    "furuichi-atsuta-30th-20261226": "ふるいちアプリ会員／LivePocket／身分証",
    "furuichi-sendai-30th-20261226": "LivePocket会員／シリアルコード／身分証",
    "furuichi-kofu-showa-30th-20261227": "LivePocket会員／写真付き身分証",
    "wellplayed-saidaiji-espeon-20261228": "店舗ポイントカード会員／Xフォロー／LivePocket",
    "mint-kichijoji-newyear-20261228": "Googleフォーム／身分証明書",
    "fukufuku-30th-20261227": "会員ログイン／購入履歴1回以上",
    "dmmyca-30th-20261229": "DMMマイカ会員／eKYC（マイナンバーカード）",
    "snkrs-corteiz-shox-20261230": "Nikeアカウント（SNKRS）",
    "wondergoo-shinseido-ganryu-30th-20261229": "店頭の二次元コード／本人確認",
    "furuichi-funabashi-30th-20261229": "LivePocket会員／写真付き身分証",
    "furuichi-ota-30th-20261229": "店頭QR（LivePocket）／身分証",
    "trecapark-yokohama-30th-20261229": "LivePocket会員／本人確認書類",
    "cardbox-shogatsu-fukubukuro-20261229": "12/22までの会員／店頭の抽選券",
    "mintgames-shinsaibashi-30th-20261230": "Googleフォーム／店舗Xフォロー／身分証",
    "hobbybase-30th-20261230": "店舗会員登録／30日以内の購入履歴",
    "tcgdice-akihabara-30th-20261231": "店舗Xフォロー＋RP／応募フォーム",
    "cardbox-yokohama-honten-30th-20261231": "カードボックス会員カード／本人確認",
    "cardbox-yokohama-nishiguchi-30th-20270103": "カードボックス会員カード／本人確認",
    "oretan-30th-20270103": "オレモバ会員証（店頭で登録）",
    "girafull-osaka-30th-20270103": "LivePocket会員／本人確認書類",
    "surugaya-takatsuki-30th-20270103": "LivePocket会員／本人確認書類",
    "tierone-shibuya-hamamatsu-30th-20261231": "Googleフォーム／マイナンバーカード",
    "plus-alpha-30th-20270101": "店舗Xフォロー＋RP／店頭購入できる方",
    "kabos-tsuruga-30th-20270103": "ロトボックス（Web）／顔写真付き本人確認書類",
    "kabos-ninomiya-30th-20270103": "ロトボックス（Web）／顔写真付き本人確認書類",
    "kirin-otaroad-30th-20270103": "LivePocket会員／本人確認書類",
    "furuichi-takanohara-30th-20270103": "LivePocket会員／顔写真付き本人確認書類",
    "fukufuku-30th-20270103": "会員／購入履歴1回以上（発送完了）",
    "tsutaya-tsukidate-30th-20270103": "店頭QR（LivePocket）／Vポイントカード・本人確認",
    "torecaocean-30th-20270104": "LivePocket会員／Xフォロー＋RP／本人確認",
    "nakayoshi-kumegawa-30th-20270105": "Xフォロー＋公式LINE／リポスト＋いいね",
    "rirai-30th-20270108": "Xフォロー＋リポスト／店頭受取",
    "cardbox-hiroshima-eb06-20270102": "カードボックス会員カード／本人確認",
    "cardbox-osaka-eb06-20270111": "カードボックス会員カード／本人確認",
    "mugiwara-kumamoto-pcc-20270104": "LivePocket会員／顔写真付き身分証明書",
    "gangi-op01-romancedawn-20270106": "ガンギ会員／Xフォロー＋RP",
    "hokkoku-tatsunokuchi-fukubukuro-20270104": "抽選ロトボックス（Web）",
    "cardshopex-fukubukuro-20270102": "Xフォロー＋リポスト＋いいね",
    "gundambase-entry-0108-20270103": "Apple ID／Googleアカウント",
    "itoyokado-30th-20270103": "LivePocket会員／顔写真付き身分証（本人のみ）",
    "otaichi-mie-30th-20270103": "お宝市番館アプリ会員（本人来店）",
    "cardlabo-7shops-30th-20270104": "Xフォロー＋RP／本人確認書類（店舗による）",
    "cardlabo-ikebukuro-30th-20270103": "Xフォロー＋RP（池袋店）",
    "cardlabo-hakata-marui-30th-20270105": "Xフォロー＋RP（博多マルイ店）",
    "cardlabo-tennoji-30th-20270106": "Xフォロー＋RP（天王寺店）",
    "kabos-geo-mikuni-wasse-30th-20270104": "ロトボックス（Web）／本人確認書類",
    "koikoi-30th-20270104": "Xフォロー＋いいね＋リポスト",
    "dmmyca-30th-newyear-20270107": "DMMマイカ会員（購入履歴の条件なし）",
    "hobbybase-30th-2nd-20270113": "店舗会員登録／30日以内の購入履歴",
    "joshin-30th-20270107": "Joshinアプリ ゴールドスマイル以上／店頭申込",
    "mrmax-onepiece-20270111": "MrMaxアプリ会員／3,000円以上購入",
    "aeonkyushu-eb06-20270110": "iAEONアプリ／九州のイオン直営店",
    "gundambase-osaka-preopen-20270111": "Apple ID／Googleアカウント",
    "hokkoku-tatsunokuchi-saihan-20270111": "抽選ロトボックス（Web）／本人確認",
}

# 必要なもの早見表（店舗 × アカウント × 本人確認 × 受け取り）
NEED_MATRIX = [
    ("ゲオ", "Pontaカード（店舗レンタル会員）＋GEO ID連携",
     "購入時に本人確認書類・店舗購入画面", "店頭・当選者本人",
     "店頭でレンタル会員の追加手続きが必要", "warn"),
    ("ホビーステーション", "LivePocket会員（氏名は身分証と一致）",
     "マイナンバーカード（購入時）", "店頭のみ",
     "応募は対象店舗から1店舗だけ", "warn"),
    ("プレミアムバンダイ", "プレミアムバンダイ会員",
     "会員情報のみ（本人確認書類の提示は不要）", "自宅発送",
     "プレバンPayは事前チャージ", "ok"),
    ("魂ウェブ商店（プレミアムバンダイ）", "プレミアムバンダイ会員（バンダイナムコID）",
     "会員情報のみ（本人確認書類の提示は不要）", "自宅発送",
     "送料・手数料は別／1人1個まで", "ok"),
    ("ポケモンセンターオンライン", "プレイヤーズクラブの本人認証＋両サイトのメール一致",
     "マイナンバーカード（本人認証）", "自宅発送",
     "当選の大半が認証済み枠。枠違いは落選対象", "heavy"),
    ("DMM通販", "DMMアカウント＋クレジットカード",
     "なし（カード決済のみ）", "オンライン購入",
     "申込後のキャンセル不可", "ok"),
    ("atmos", "atmos会員（無料）",
     "なし（会員登録情報）", "自宅発送",
     "当選メールなし。履歴で確認", "ok"),
    ("エディオンネットショップ", "エディオン各種会員＋5,000円以上の購入履歴",
     "SMS認証（携帯番号）", "自宅発送・事前決済",
     "購入履歴がないと応募できない", "heavy"),
    ("イトーヨーカドー", "LivePocket会員＋店頭のQRコードから応募",
     "写真付き身分証明書（受け取り時）", "店頭（12/25〜12/27）",
     "一部店舗のみ実施。代理は不可", "warn"),
    ("エディオン", "エディオン各種会員＋SMSが受け取れる携帯電話",
     "会員カード・当選SMS（本人確認書類を求められる場合あり）", "店頭／ネットは事前決済",
     "トレカ・キャピタルとの重複応募は全無効", "heavy"),
    ("あみあみ", "amiami.jpのアカウント＋メールマガジン購読",
     "なし（会員情報のみ）", "自宅発送",
     "5,000円以上の購入履歴があると優先", "ok"),
    ("イオンスタイルオンライン", "イオンスタイルオンライン会員＋同一名義のイオンカード",
     "なし（イオンカードの名義で判定）", "自宅発送（1点ごとに送料550円）",
     "イオンカードがないと応募できない", "heavy"),
    ("ファミマオンライン", "ファミマオンライン会員＋メールマガジン会員",
     "なし（店舗で受け取るだけ）", "ファミリーマート店舗受取",
     "受取期限を過ぎると商品は処分・返金なし", "warn"),
    ("mita sneakers", "なし（公式のデジタル抽選フォームから応募）",
     "顔写真付き身分証明書またはInstagram", "店頭／通販（代金引換）",
     "店頭抽選との重複応募は不可", "warn"),
    ("ツルマイ模型", "ツルマイ模型の無料会員（抽選フォームから応募）",
     "なし（会員情報のみ）", "通販（購入URLから）",
     "同一住所・電話番号の複数応募は無効", "ok"),
    ("ホビーサーチ", "ホビーサーチの会員（無料）",
     "なし（会員情報のみ）", "通販（自宅発送）",
     "一世帯1点まで／抽選商品はキャンセル不可", "ok"),
    ("Nike SNKRS", "Nikeアカウント（SNKRSアプリ）",
     "なし（アカウント情報のみ）", "自宅発送",
     "抽選の受付は9:00〜9:30の30分だけ", "warn"),
    ("THE GUNDAM BASE（ガンダムベース）", "Apple IDまたはGoogleアカウント（入店抽選システム）",
     "マイナンバーカードまたはパスポート（入店時）", "店頭入店（購入権ではない）",
     "無断キャンセルで30日間当選停止", "warn"),
    ("TSUTAYA築館店（宮城県）", "LivePocket会員",
     "運転免許証またはマイナンバーカード＋当選画面", "店頭購入のみ",
     "宮城県の店舗。代理購入は不可", "warn"),
    ("ビルダーズノート（ガンダム公式アプリ）", "ビルダーズノート会員（無料）＋クレジットカード",
     "なし（会員情報のみ）", "自宅発送（2027年5月以降）",
     "選抜選挙の参加・投票で応募口数が増える", "ok"),
    ("TSUTAYA TRADING CARD錦糸町", "LivePocket会員（氏名は身分証と一致）",
     "運転免許証またはマイナンバーカード", "店頭購入のみ（東京都）",
     "再入荷分はシュリンクを剥がして渡す", "warn"),
    ("しまむらパーク", "しまむらパーク会員（応募はアプリのみ）",
     "なし（会員情報のみ）", "自宅配送のみ",
     "1点ごとの注文・ほかと同梱不可", "warn"),
    ("楽天ブックス", "楽天会員＋お届け先の住所登録（1世帯1名まで）",
     "なし（会員情報のみ）", "自宅発送（宅配・ポスト投函のみ）",
     "住所未登録・過去に購入済み・複数アカウントは無効", "heavy"),
    ("カードラボ（広島店）", "Xアカウント（店舗アカウントをフォロー＋対象ポストをリポスト）",
     "顔写真付きの本人確認書類（購入時）", "店頭購入のみ（広島店）",
     "当選連絡はXのDM。DMを受信できる設定に", "warn"),
    ("GIRAFULL（ジラフル）各店", "LivePocket会員（事前登録）",
     "顔写真付きの身分証明書（免許証・学生証・マイナンバーカード等）", "店頭購入（応募した店舗）",
     "各店1回まで・お一人様1回のみ", "warn"),
    ("ONE PIECEカードゲーム 公式ショップ／デクスタ", "ナムコパークス会員（バンダイナムコID）",
     "本人確認書類＋顔認証（販売時）", "店頭販売のみ（指定日時）",
     "1人1回・1店舗まで／1BOX24パックまで", "heavy"),
    ("THE GUNDAM BASE（福岡・新千歳・GUNDAM SIDE-F）", "Apple IDまたはGoogleアカウント（入店抽選システム）",
     "マイナンバーカードまたはパスポート（提示を求められる場合あり）", "店頭（2027/1/1の指定時間）",
     "お楽しみ袋は1人1つまで・中身は選べない", "warn"),
    ("メガトレショップ（プレミアムバンダイ支店）", "プレミアムバンダイ会員（バンダイナムコID）",
     "会員情報のみ（本人確認書類の提示は不要）", "自宅発送（2027年1月）",
     "アウトレット品のため箱の傷・凹みの交換は不可", "ok"),
    ("フルコンプ（8店舗）", "LivePocket会員（電話番号認証）＋プレイヤーズクラブのプレイヤーID",
     "実物のマイナンバーカード（購入時）", "店頭購入（応募した店舗）",
     "応募は1人1回・1店舗のみ／1/14〜17閉店まで", "heavy"),
    ("キデイランド（吉祥寺店・二子玉川店）", "LivePocket会員（本名・生年月日で登録）",
     "氏名・生年月日が確認できる身分証（購入時）", "店頭購入（1/3〜1/5の3日間）",
     "シュリンクを外して渡す／代理不可", "warn"),
    ("TSUTAYA AZ岡南店（岡山県）", "LivePocket会員（身分証と同じ氏名）",
     "顔写真付きの公的身分証明書（購入時）", "店頭購入（岡山県の店舗）",
     "外箱を開封してパックのみ渡す", "warn"),
    ("カードラボ（4店舗）", "Xアカウント（店舗アカウントをフォロー＋対象ポストをリポスト）",
     "顔写真付きの本人確認書類（姫路店は必須）", "店頭購入（応募した店舗）",
     "当選連絡はXのDM。バラパックでのお渡し", "warn"),
    ("カードボックス広島店", "CARD BOX／NextOne メンバーズカード（対象10店）",
     "本人確認書類＋応募に使った会員カード＋当選画面（スクショ不可）", "店頭購入（広島店）",
     "1人1口・当選結果の個別通知なし", "heavy"),
    ("DMMマイカ", "DMMマイカ会員＋本人確認（eKYC・マイナンバーカード）",
     "本人確認（eKYC・マイナンバーカード）", "自宅発送",
     "購入履歴の条件なし。1人1回・1BOX・7,200円", "warn"),
    ("ホビーショップタムタム岡山店", "タムカ会員（タムタムの会員カード）",
     "会員カード（店頭受付のため本人確認あり）", "店頭購入（12/26閉店20時まで）",
     "店頭受付のみ・上限到達で終了", "warn"),
    ("カードラボ（大宮店・池袋店・水戸店・甲府店）", "Xアカウント（店舗アカウントをフォロー＋対象ポストをリポスト）",
     "顔写真付きの本人確認書類（購入時・提示の場合あり）", "店頭購入（応募した店舗）",
     "当選連絡はXのDM。シュリンク・外箱なしのパック渡し", "warn"),
    ("カードボックス京都店", "CARD BOX／NextOne メンバーズカード（会員番号）",
     "本人確認書類＋応募に使った会員カード＋当選画面（スクショ不可）", "店頭購入（12/27 10:00〜12/31 18:00）",
     "1人1口・当選結果の個別通知なし", "heavy"),
    ("ふるいち（イオンモール熱田店・仙台泉大沢店・甲府昭和店）", "LivePocket会員（熱田店はふるいちポイントアプリの登録会員番号も必要）",
     "現住所記載の顔写真付き本人確認書類", "店頭購入（応募した店舗）",
     "ゲスト会員は応募不可／代理購入・重複応募は無効", "warn"),
    ("ウェルプレイド 天満屋ハピーズ西大寺モール店（岡山県）", "店舗ポイントカード会員＋公式Xフォロー＋LivePocket会員",
     "本人確認書類＋店舗会員証（購入時）", "店頭購入（2027/1/1〜1/3 9:30〜21:00）",
     "店頭での通常販売なし／1人1回", "warn"),
    ("ミント吉祥寺店（吉祥寺パルコ5F）", "Googleフォームで応募（希望商品を選択）",
     "身分証明書＋当選メール", "店頭購入（2027/1/2〜1/4）",
     "お一人様1回／中学生以下は保護者同伴", "warn"),
    ("福福トレカ 通販店", "会員ログイン＋福福トレカ ポケモンカード通販店での購入履歴1回以上",
     "なし（会員情報のみ）", "自宅発送（送料別）",
     "初めての人は購入・発送完了後から抽選に参加可", "heavy"),
    ("THE GUNDAM BASE（渋谷店・名古屋店・広島店）", "Apple IDまたはGoogleアカウント（入店抽選システム）",
     "マイナンバーカードまたはパスポート（提示の場合あり）", "店頭入店（1/8〜1/14の指定日時）",
     "無断キャンセルで30日間当選停止", "warn"),
    ("イトーヨーカドー（8店舗）", "LivePocket会員（氏名は身分証と同じ表記）",
     "顔写真付き身分証明書の原本＋LivePocket当選QR（スクショ不可）", "店頭購入（1/22〜1/24・応募した店舗）",
     "当選者本人のみ／代理購入不可", "warn"),
    ("お宝市番館 三重本店", "お宝市番館アプリ会員",
     "本人確認（店頭で本人が購入）", "店頭購入（1/16〜18）",
     "代理購入・郵送不可／複数アカウント無効", "warn"),
    ("カードラボ（7店舗）", "Xアカウント（店舗アカウントをフォロー＋対象ポストをリポスト）",
     "身分証明書（提示の場合あり・店舗により顔写真付き）", "店頭購入（1/8〜1/14、岡山西口は1/9〜15）",
     "バラパック渡し／DMで当選連絡", "warn"),
    ("カードラボ（池袋店）", "Xアカウント（店舗アカウントをフォロー＋対象ポストをリポスト）",
     "身分証明書（提示の場合あり）", "店頭購入（1/6〜1/10）",
     "バラパック渡し／追加抽選・繰上げなし", "warn"),
    ("カードラボ（博多マルイ店）", "Xアカウント（店舗アカウントをフォロー＋対象ポストをリポスト）",
     "身分証明書（提示の場合あり）", "店頭購入（1/9〜1/15）",
     "バラパック渡し／代理購入不可", "warn"),
    ("カードラボ（天王寺店）", "Xアカウント（店舗アカウントをフォロー＋対象ポストをリポスト）",
     "身分証明書（提示の場合あり）", "店頭購入（1/9〜1/17）",
     "バラパック渡し／延長不可", "warn"),
    ("SuperKaBoS＋ゲオ 三国店・wasse店", "抽選ロトボックス（Web）",
     "運転免許証・マイナンバーカード・在留カード＋当選画面", "店頭購入（三国1/8〜10・wasse1/9〜11）",
     "1人1回・いずれか1BOX／通知なし", "warn"),
    ("こいこいトレカ", "Xアカウント（@koikoitcgをフォロー＋いいね＋リポスト）",
     "なし（DMで当選連絡）", "店頭購入",
     "詳細は当選DMで案内", "ok"),
    ("DMMマイカ（新春抽選）", "DMMマイカ会員",
     "なし（会員情報のみ）", "自宅発送（1/8以降順次）",
     "1人1回・1BOXまで／変更・取消不可", "ok"),
    ("HOBBY BASE (R) オンライン", "店舗会員登録＋Googleアカウント（Googleフォーム）",
     "なし（会員情報のみ）", "自宅発送（送料700円）",
     "過去30日以内または期間中の購入履歴が必要", "heavy"),
    ("ジョーシン（各店）", "Joshinアプリ（ゴールドスマイル会員以上）",
     "抽選申込票＋申込時の携帯端末（購入時）", "店頭購入（1/9 11:00〜1/11・応募した店舗）",
     "1人1回・20パックまで／シュリンク外し", "heavy"),
    ("ミスターマックス（MrMax）", "MrMaxアプリ会員＋期間中に税別3,000円以上の購入＋プッシュ通知許可",
     "本人確認（店頭で本人が購入）", "店頭購入（1/19〜1/31・選んだ店舗）",
     "3商品共通で1人1回／購入は本人のみ", "warn"),
    ("イオン九州", "iAEONアプリ（iAEON ID）",
     "当選クーポン提示（アプリ画面のみ・スクショ不可）", "店頭購入（1/30〜2/3・指定店舗の玩具コーナー）",
     "1人1回・1BOXまで／店舗変更不可", "warn"),
    ("THE GUNDAM BASE OSAKA（プレオープン）", "Apple IDまたはGoogleアカウント（入店抽選システム）",
     "なし（入店抽選）", "店頭入店（2/3 13:00〜17:00・ルクア サウス11階）",
     "1時間枠完全入替制／購入権ではない", "warn"),
    ("北国書林 辰口店（再販）", "抽選ロトボックス（Web）",
     "運転免許証・マイナンバーカード・在留カード＋当選画面", "店頭購入（石川県能美市）",
     "1人1回・重複応募無効／通知なし", "warn"),
]


# ---------------------------------------------------------------
# ユーティリティ
# ---------------------------------------------------------------
def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def dt(iso):
    return datetime.fromisoformat(iso).astimezone(JST)


def md(d):
    return f"{d.month}/{d.day}({WDAYS[d.weekday()]})"


def md_long(d):
    return f"{d.month}月{d.day}日({WDAYS[d.weekday()]})"


def remaining(end):
    diff = (end - NOW).total_seconds()
    if diff <= 0:
        return ("受付終了", "ended")
    hours = diff / 3600
    if hours < 1:
        return (f"あと{max(1, int(diff // 60))}分", "urgent")
    if hours < 24:
        return (f"あと{int(hours)}時間", "urgent")
    days = max(1, round(hours / 24))
    if days <= 3:
        return (f"あと{days}日", "urgent")
    if days <= 14:
        return (f"あと{days}日", "soon")
    return (f"あと{days}日", "normal")


def sort_items():
    return sorted(ITEMS, key=lambda i: dt(i["apply_end"]))


def search_text(item):
    d = DETAIL[item["id"]]
    parts = [item["title"], d["short"], item["shop"], CATS[item["category"]][0],
             d["price"], d["result"], d["purchase"], d["receipt"], d["note"],
             " ".join(d["need"]), " ".join(item.get("requirements", []))]
    return esc(" ".join(parts).lower())


def price_sort(item):
    p = DETAIL[item["id"]]["price_min"]
    return "" if p is None else str(p)


# ---------------------------------------------------------------
# 共通パーツ
# ---------------------------------------------------------------
FAVICON = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'%3E"
    "%3Crect width='48' height='48' rx='11' fill='%231c2b4a'/%3E"
    "%3Cpath d='M13 15h22v18H13z' fill='none' stroke='%23faf7f1' stroke-width='2.6' stroke-linejoin='round'/%3E"
    "%3Cpath d='M20 15v18' stroke='%23faf7f1' stroke-width='2.6' stroke-dasharray='3 3'/%3E"
    "%3Ccircle cx='28.5' cy='21.5' r='3.6' fill='%23dd4f2e'/%3E"
    "%3Cpath d='M24 29h6' stroke='%23faf7f1' stroke-width='2.6' stroke-linecap='round'/%3E%3C/svg%3E"
)

BRAND_SVG = """<svg class="brand-mark" viewBox="0 0 48 48" aria-hidden="true">
        <rect width="48" height="48" rx="11" fill="#1c2b4a"/>
        <path d="M13 15h22v18H13z" fill="none" stroke="#faf7f1" stroke-width="2.6" stroke-linejoin="round"/>
        <path d="M20 15v18" stroke="#faf7f1" stroke-width="2.6" stroke-dasharray="3 3"/>
        <circle cx="28.5" cy="21.5" r="3.6" fill="#dd4f2e"/>
        <path d="M24 29h6" stroke="#faf7f1" stroke-width="2.6" stroke-linecap="round"/>
      </svg>"""

FOOTER_SVG = """<svg viewBox="0 0 48 48" aria-hidden="true">
            <rect width="48" height="48" rx="11" fill="#ffffff" opacity=".12"/>
            <path d="M13 15h22v18H13z" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linejoin="round"/>
            <path d="M20 15v18" stroke="#ffffff" stroke-width="2.6" stroke-dasharray="3 3"/>
            <circle cx="28.5" cy="21.5" r="3.6" fill="#dd4f2e"/>
            <path d="M24 29h6" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>
          </svg>"""

NAV = [
    ("#list", "抽選一覧", "list"),
    ("#compare", "比較表", "compare"),
    ("#needs", "必要なもの", "needs"),
    ("#articles", "新着記事", "articles"),
    ("#about", "サイトについて", "about"),
]


def header(prefix="", active=""):
    links = []
    for href, label, key in NAV:
        cur = ' aria-current="page"' if key == active else ""
        links.append(f'      <a href="{prefix}index.html{href}"{cur}>{label}</a>')
    return f"""<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{prefix}index.html" aria-label="{SITE} トップページ">
      {BRAND_SVG}
      <span class="brand-text">
        <span class="brand-name">抽選ノート</span>
        <span class="brand-sub">CHUSEN NOTE</span>
      </span>
    </a>
    <button class="nav-toggle" id="navToggle" type="button" aria-expanded="false" aria-controls="globalNav">メニュー</button>
    <nav class="global-nav" id="globalNav" aria-label="メインナビゲーション">
{chr(10).join(links)}
    </nav>
    <span class="header-meta"><span class="live-dot" aria-hidden="true"></span>最終確認 {VERIFIED.strftime('%Y.%m.%d')}</span>
  </div>
</header>"""


def footer(prefix=""):
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <div class="footer-brand">{FOOTER_SVG} 抽選ノート</div>
        <p>限定品・新作ホビーの抽選を「締切」だけでなく「当選したあとの期限」まで整理する早見表サイトです。価格・期間・条件は各社の公式ページで確認し、確認日を明記しています。</p>
      </div>
      <div>
        <h3>コンテンツ</h3>
        <ul>
          <li><a href="{prefix}index.html#list">抽選一覧</a></li>
          <li><a href="{prefix}index.html#compare">比較表</a></li>
          <li><a href="{prefix}index.html#needs">必要なもの早見表</a></li>
          <li><a href="{prefix}articles/latest.html">最新のまとめ記事（1/2更新）</a></li>
          <li><a href="{prefix}articles/2026-12-15-lottery-summary.html">12月15日のまとめ記事</a></li>
          <li><a href="{prefix}articles/2026-12-12-lottery-summary.html">12月12日のまとめ記事</a></li>
          <li><a href="{prefix}articles/2026-12-10-lottery-summary.html">12月10日のまとめ記事</a></li>
          <li><a href="{prefix}articles/2026-12-08-lottery-summary.html">12月8日のまとめ記事</a></li>
        </ul>
      </div>
      <div>
        <h3>サイト情報</h3>
        <ul>
          <li><a href="{prefix}about.html">サイトについて・編集方針</a></li>
          <li><a href="{prefix}privacy.html">プライバシーポリシー</a></li>
          <li><a href="{prefix}terms.html">利用規約・免責事項</a></li>
          <li><a href="{prefix}contact.html">お問い合わせ</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© 2026 抽選ノート</span>
      <span>掲載情報の最終確認：{VERIFIED.strftime('%Y年%-m月%-d日 %H:%M')} ／ 抽選の期間・条件は変更されることがあります</span>
    </div>
  </div>
</footer>"""


def layout(title, description, main_html, prefix="", og_type="website", active="", canonical="", extra_head="", og_image=True):
    url = BASE_URL + canonical
    image_meta = ""
    if og_image:
        image_meta = f'''
<meta property="og:image" content="{BASE_URL}assets/img/ogp.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">'''
    else:
        image_meta = '<meta name="twitter:card" content="summary">'
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-PZN9KW6ZF2"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-PZN9KW6ZF2');
</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="VWJYhUxqUzDmyqvqa4jPDRlBFnuYkOCkYJqX2zQjTI4" />
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="#1c2b4a">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="ja_JP">{image_meta}
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="{prefix}assets/css/site.css">{extra_head}
</head>
<body>
<a class="skip-link" href="#main">本文へスキップ</a>
{header(prefix, active)}
<main id="main">
{main_html}
</main>
{footer(prefix)}
<script src="{prefix}assets/js/site.js" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------
# トップページ
# ---------------------------------------------------------------
def ad_slot(kind, label, size):
    return f"""<div class="ad-slot {kind}" aria-hidden="true"><strong>広告枠</strong><span>{label}（{size}）</span></div>"""


def card_html(item):
    d = DETAIL[item["id"]]
    cat_label, cat_color, cat_soft = CATS[item["category"]]
    end = dt(item["apply_end"])
    r_text, r_level = remaining(end)
    badge_title = f"{VERIFIED.strftime('%Y年%-m月%-d日 %H:%M')}時点の残り時間"

    needs = "".join(f'<span class="chip-s">{esc(n)}</span>' for n in d["need"])

    return f"""    <article class="tcard" data-id="{item['id']}" data-cat="{item['category']}" data-shop="{esc(item['shop'])}" data-price="{price_sort(item)}" data-end="{item['apply_end']}" data-search="{search_text(item)}" style="--cat:{cat_color};--cat-soft:{cat_soft}">
      <div class="tcard-head">
        <span class="tag tag-cat">{cat_label}</span>
        <span class="tag tag-shop">{esc(item['shop'])}</span>
        <span class="pill pill-verified">公式で確認</span>
        <span class="badge badge--{r_level}" data-badge title="{badge_title}">{r_text}</span>
      </div>
      <h3 class="tcard-title">{esc(item['title'])}</h3>
      <div class="deadline">
        <span class="deadline-label">応募締切</span>
        <span class="deadline-date">{end.month}月{end.day}日<span class="wd">({WDAYS[end.weekday()]})</span> <b>{end.strftime('%H:%M')}</b></span>
      </div>
      <dl class="facts">
        <div><dt>価格</dt><dd>{esc(d['price'])}</dd></div>
        <div><dt>受け取り</dt><dd>{esc(d['receipt'])}</dd></div>
        <div><dt>結果発表</dt><dd>{esc(d['result'])}</dd></div>
        <div><dt>購入期限</dt><dd>{esc(d['purchase'])}</dd></div>
      </dl>
      <p class="req"><span class="req-label">必要なもの</span>{needs}</p>
      <p class="caution"><b>ひとこと：</b>{esc(d['note'])}</p>
      <div class="tcard-foot">
        <span class="verified"><b>確認日：</b>{VERIFIED.strftime('%Y年%-m月%-d日 %H:%M')}<br><b>出典：</b>{esc(item['shop'])} 公式ページ</span>
        <a class="btn-official" href="{esc(item['entry_url'])}" target="_blank" rel="noopener noreferrer">公式ページを見る
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>
        </a>
      </div>
    </article>"""


def table_row(item):
    d = DETAIL[item["id"]]
    cat_label, cat_color, cat_soft = CATS[item["category"]]
    end = dt(item["apply_end"])
    r_text, _ = remaining(end)
    return f"""        <tr data-cat="{item['category']}" data-shop="{esc(item['shop'])}" data-price="{price_sort(item)}" data-end="{item['apply_end']}" data-search="{search_text(item)}">
          <td class="td-date">{md(end)} <b>{end.strftime('%H:%M')}</b><small>{r_text}</small></td>
          <td><span class="prod">{esc(d['short'])}</span><span class="tcat" style="--cat:{cat_color};--cat-soft:{cat_soft}">{cat_label}</span> <span class="shopname">{esc(item['shop'])}</span></td>
          <td class="td-price">{esc(d['price'])}</td>
          <td class="td-result"><span class="mini"><i>結果</i>{esc(d['result'])}</span><span class="mini"><i>購入</i>{esc(d['purchase'])}</span></td>
          <td>{esc(NEED_TABLE[item['id']])}</td>
          <td><a class="official-link" href="{esc(item['entry_url'])}" target="_blank" rel="noopener noreferrer">公式↗</a></td>
        </tr>"""


def need_cards():
    out = []
    for shop, account, ident, receipt, tag, level in NEED_MATRIX:
        out.append(f"""      <div class="need-card">
        <div class="need-head"><h3>{esc(shop)}</h3><span class="who who-{level}">{esc(tag)}</span></div>
        <dl>
          <div><dt>アカウント</dt><dd>{esc(account)}</dd></div>
          <div><dt>本人確認</dt><dd>{esc(ident)}</dd></div>
          <div><dt>受け取り</dt><dd>{esc(receipt)}</dd></div>
        </dl>
      </div>""")
    return "\n".join(out)


def index_main():
    items = sort_items()
    total = len(items)
    next_item = items[0]
    nd = DETAIL[next_item["id"]]
    nend = dt(next_item["apply_end"])
    nr_text, nr_level = remaining(nend)
    week_count = sum(1 for i in items if (dt(i["apply_end"]) - NOW).days < 7)

    cards = "\n".join(card_html(i) for i in items)
    rows = "\n".join(table_row(i) for i in items)

    chips = [f'<button class="chip" type="button" data-cat="all" aria-pressed="true">すべて<span class="num">{total}</span></button>']
    for key, (label, color, _soft) in CATS.items():
        n = sum(1 for i in items if i["category"] == key)
        chips.append(f'<button class="chip" type="button" data-cat="{key}" aria-pressed="false"><span class="swatch" style="background:{color}"></span>{label}<span class="num">{n}</span></button>')

    shops = {}
    for i in items:
        shops[i["shop"]] = shops.get(i["shop"], 0) + 1
    shop_btns = "\n".join(
        f'            <li><button type="button" data-shop="{esc(s)}">{esc(SHOP_SHORT.get(s, s))}<span class="n">{n}</span></button></li>'
        for s, n in shops.items())

    cal = "\n".join(
        f'            <li><span class="d">{md(dt(i["apply_end"]))}</span><span class="t">{esc(DETAIL[i["id"]]["short"])}<span class="s">{esc(SHOP_SHORT.get(i["shop"], i["shop"]))}</span></span></li>'
        for i in items)

    return f"""<div id="top"></div>

<section class="hero">
  <div class="wrap hero-inner">
    <div class="hero-copy">
      <p class="kicker"><span class="dot" aria-hidden="true"></span>2027年1月 保存版・公式確認済み</p>
      <h1>締切の先まで、<br><span class="mark">見えている</span>抽選ノート。</h1>
      <p class="hero-lead">ポケカ・ガンプラ・フィギュア・スニーカー・福袋。いま応募できる抽選を、締切・結果発表・購入期限・必要な本人確認まで並べました。当選したのに買い逃す、をなくすための一覧です。</p>
      <ul class="hero-stats">
        <li><b>{total}</b><span class="u">件</span>を収録</li>
        <li><b>{total}</b><span class="u">件</span>が公式確認済み</li>
        <li><b>{week_count}</b><span class="u">件</span>が7日以内に締切</li>
        <li>最終確認 <b>{VERIFIED.strftime('%-m/%-d %H:%M')}</b></li>
      </ul>
    </div>
    <aside class="hero-ticket" aria-label="いちばん近い締切">
      <div class="ticket">
        <p class="ticket-eye">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>
          いちばん近い締切
        </p>
        <p class="ticket-date">{md_long(nend)} {nend.strftime('%H:%M')} まで</p>
        <h2 class="ticket-title">{esc(nd['short'])}</h2>
        <p class="ticket-shop">{esc(next_item['shop'])}／{esc(nd['price'])}</p>
        <div class="ticket-cut" aria-hidden="true"></div>
        <div class="ticket-foot">
          <span class="ticket-count" data-hero-count data-end="{next_item['apply_end']}">
            <b class="js-count-num">{re.sub(r'[^0-9]', '', nr_text) or '—'}</b>
            <span class="small js-count-unit">{'時間後' if '時間' in nr_text else ('日後' if '日' in nr_text else nr_text)}</span>
          </span>
          <a class="ticket-link" href="#list">一覧で見る ↓</a>
        </div>
      </div>
    </aside>
  </div>
</section>

<section class="toolbar" aria-label="抽選の絞り込みと検索">
  <div class="wrap">
    <div class="search-row">
      <div class="search-box">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
        <label class="sr-only" for="searchInput">キーワードで検索</label>
        <input id="searchInput" type="search" placeholder="商品名・店舗で検索（例：ポケカ、atmos、ガンプラ）" autocomplete="off">
        <button class="clear-btn" id="clearBtn" type="button" aria-label="検索をクリア">×</button>
      </div>
      <div class="select-wrap">
        <label class="sr-only" for="sortSelect">並び替え</label>
        <select class="sort-select" id="sortSelect">
          <option value="soon">締切が近い順</option>
          <option value="price">価格が安い順</option>
          <option value="shop">販売店名順</option>
        </select>
        <svg viewBox="0 0 12 8" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M1 1l5 5 5-5"/></svg>
      </div>
    </div>
    <div class="chips" id="catChips" role="group" aria-label="カテゴリで絞り込む">
      <span class="chips-label">カテゴリ</span>
      {' '.join(chips)}
    </div>
  </div>
</section>

<div class="wrap layout">
  <div class="content">
    {ad_slot('ad-leader', 'AdSense レスポンシブ', '目次上')}

    <div id="list"></div>

    <div class="result-bar">
      <p class="result-count" id="resultCount" aria-live="polite"><b>{total}</b> 件を表示 <span>／ 全{total}件</span></p>
      <p class="result-note">価格は税込・公式ページの表示にもとづきます</p>
    </div>

    <div class="card-list" id="lotteryList">
{cards}
    </div>

    <div class="empty" id="emptyState" hidden>
      <strong>条件に合う抽選が見つかりませんでした</strong>
      キーワードを短くするか、カテゴリの絞り込みを解除してみてください。
      <br><button type="button" id="resetBtn">すべての条件をリセット</button>
    </div>

    {ad_slot('ad-infeed', 'AdSense レスポンシブ', '一覧の途中')}

    <section class="section" id="compare">
      <div class="section-head">
        <h2>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>
          締切・結果発表・購入期限の比較表
        </h2>
        <p>表示中の抽選を一覧表で確認できます（スマホは横にスクロール）</p>
      </div>
      <div class="table-card">
        <div class="table-scroll">
          <table class="compare-table">
            <thead>
              <tr><th>応募締切</th><th>商品／販売店</th><th>価格（税込）</th><th>結果発表／購入期限</th><th>必要なもの</th><th>公式</th></tr>
            </thead>
            <tbody id="compareBody">
{rows}
            </tbody>
          </table>
        </div>
        <p class="table-note">※「結果発表」「購入期限」は各社公式ページの記載にもとづきます。当選後の注文期限は短いものが多いため、結果発表日をカレンダーに登録しておくのがおすすめです。</p>
      </div>
    </section>

    <section class="section" id="needs">
      <div class="section-head">
        <h2>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3l8 4v5c0 5-3.4 7.8-8 9-4.6-1.2-8-4-8-9V7l8-4z"/><path d="M8.8 12l2.2 2.2 4.2-4.4"/></svg>
          応募前にそろえるもの 早見表
        </h2>
        <p>店舗ごとに必要なアカウントと本人確認を整理しました</p>
      </div>
      <div class="need-grid">
{need_cards()}
      </div>
      <p class="table-note" style="margin-top:12px">※本人確認の方法・必要書類は各社の案内で変わることがあります。応募前に公式ページでご確認ください。詳しくは<a href="articles/2026-12-02-lottery-summary.html#checklist">初回まとめ記事のチェックリスト</a>にまとめています。</p>
    </section>

    <section class="section" id="articles">
      <div class="section-head">
        <h2>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 3h9l4 4v14H6z"/><path d="M9 12h7M9 16h5"/></svg>
          新着記事
        </h2>
        <p>抽選の探し方から当選後の流れまで</p>
      </div>
      <a class="article-card" href="articles/latest.html">
        <div class="article-thumb" aria-hidden="true">
          <span class="ym">2027 / 01</span>
          <span class="day">02</span>
          <span class="num">全{total}件</span>
        </div>
        <div class="article-body">
          <span class="flag">最新まとめ（毎回更新）</span>
          <h3>最新の抽選まとめ｜2027年1月2日更新：受付終了4件を整理し、カードラボ4件（7店舗・池袋・博多マルイ・天王寺）／イトーヨーカドー8店舗／お宝市番館三重／DMMマイカ新春／HOBBY BASE第2弾／ジョーシン／ミスターマックス／イオン九州／ガンダムベース入店・大阪プレオープン／北国書林再販など16件を追加。今日1/2はカードボックス広島店・カードショップEXが締切、明日1/3は17件が集中</h3>
          <p>固定URLの最新まとめページです。更新のたびにこのページを上書きし、本文の先頭に「2027-01-02更新：…」と今回の変更を1行で残しています。今日1/2はカードボックス広島店 ワンピEB-06（23:59）とカードショップEX福袋（23:59）が締切。明日1/3はフルコンプ8店（11:59）・お宝市番館三重（23:00）・ガンダムベース入店抽選（23:59）・イトーヨーカドー8店舗（23:59）・カードラボ池袋店（23:59）・魂ウェブ キュリオス2次（23:00）など計17件が締切です。</p>
          <span class="more">最新まとめを読む →</span>
        </div>
      </a>
      <p class="table-note" style="margin:-2px 0 14px">※最新まとめは固定URL（<code>articles/latest.html</code>）で毎回上書き更新しています。日付ごとの記録は下のアーカイブに残しています。</p>
      <a class="article-card" href="articles/2026-12-15-lottery-summary.html">
        <div class="article-thumb" aria-hidden="true">
          <span class="ym">2026 / 12</span>
          <span class="day">15</span>
          <span class="num">全21件</span>
        </div>
        <div class="article-body">
          <span class="flag">アーカイブ</span>
          <h3>【2026年12月15日】抽選まとめ更新｜年末のポケカはイオン・ホビステ、ガンプラはガンダムベースのアイテム抽選へ。新着はプレバンのトレカ4点とTEKKEN×NIKEなど12件</h3>
          <p>イオンはポケカ2商品が12/16 23:59まで、ホビステの30th CELEBRATION再販は12/17 23:59まで。新規はプレバンのUNION ARENA・DB・ワンピ2点とMGリバティアストレイ、ガンダムベース渋谷のアイテム抽選と12/25・26の入店抽選、atmosのTEKKEN×NIKE、SNKRSのAir Max 95、ツルマイ模型の再販11キットなど12件。終了9件を整理し、掲載は21件になりました。</p>
          <span class="more">記事を読む →</span>
        </div>
      </a>
      <a class="article-card" href="articles/2026-12-12-lottery-summary.html">
        <div class="article-thumb" aria-hidden="true">
          <span class="ym">2026 / 12</span>
          <span class="day">12</span>
          <span class="num">全18件</span>
        </div>
        <div class="article-body">
          <span class="flag">まとめ</span>
          <h3>【2026年12月12日】抽選まとめ更新｜ポケカの抽選は楽天ブックスへ、新着は仮面ライダークウガ事後抽選とツルマイ模型・atmos 3足など7件</h3>
          <p>スペースジャムは本日SNKRSで抽選、mitaは当選発表。新規は楽天ブックスのポケカ7商品（12/14 9:59まで）、魂ウェブの仮面ライダークウガ事後抽選（2027/1/10まで）、ツルマイ模型2点、atmos 3足です。終了7件を整理し、掲載は18件になりました。</p>
          <span class="more">記事を読む →</span>
        </div>
      </a>
      <a class="article-card" href="articles/2026-12-10-lottery-summary.html">
        <div class="article-thumb" aria-hidden="true">
          <span class="ym">2026 / 12</span>
          <span class="day">10</span>
          <span class="num">全18件</span>
        </div>
        <div class="article-body">
          <span class="flag">まとめ</span>
          <h3>【2026年12月10日】抽選まとめ更新｜SPACE JAMとワンピOP-18が今夜締切、新着はビルダーズノート・しまむらパーク・TSUTAYA錦糸町など5件</h3>
          <p>atmosの8足とツルマイ模型・イオン・ガンギなど16件が受付を終え、掲載は18件になりました。新規はガンプラ再販会議（12/14まで）、硯×GUNPLA RG（2027/1/4まで）、ワンピOP-16、TSUTAYA錦糸町の30th（12/12まで）、しまむらパークのポケカ5種（12/13まで）です。</p>
          <span class="more">記事を読む →</span>
        </div>
      </a>
      <a class="article-card" href="articles/2026-12-08-lottery-summary.html">
        <div class="article-thumb" aria-hidden="true">
          <span class="ym">2026 / 12</span>
          <span class="day">08</span>
          <span class="num">全29件</span>
        </div>
        <div class="article-body">
          <span class="flag">まとめ</span>
          <h3>【2026年12月8日】抽選まとめ更新｜あみあみ・DMMの大型抽選が本日終了、ガンダムベース入店抽選とSNKRSのスペースジャムが新規</h3>
          <p>本日13:59でポケカ再販6種（あみあみ）、15:00でDMMのクリスマスホビーが締切。代わりにDMMのガンプラ再販抽選（12/9 15:00まで）、ガンダムベースの入店事前抽選（12/13まで）、SNKRSのスペースジャム、atmosの新着3足を追加し、掲載は29件になりました。</p>
          <span class="more">記事を読む →</span>
        </div>
      </a>
      <a class="article-card" href="articles/2026-12-07-lottery-summary.html">
        <div class="article-thumb" aria-hidden="true">
          <span class="ym">2026 / 12</span>
          <span class="day">07</span>
          <span class="num">全24件</span>
        </div>
        <div class="article-body">
          <span class="flag">まとめ</span>
          <h3>【2026年12月7日】抽選まとめ更新｜ポケカ30周年の抽選が本日締切、あみあみ・イオン・ファミマの再販抽選がスタート</h3>
          <p>本日16:59でポケモンセンターの30周年記念商品3種、15:00でガンダムアシュタロンが締切。あみあみ・イオンスタイル・ガンギのポケカ再販、ツルマイ模型のガンプラ、プレバンのワンピカード2次、ファミマのEAST BLUE、atmosとmitaのスニーカーを追加し、掲載は24件になりました。</p>
          <span class="more">記事を読む →</span>
        </div>
      </a>
      <a class="article-card" href="articles/2026-12-05-lottery-summary.html">
        <div class="article-thumb" aria-hidden="true">
          <span class="ym">2026 / 12</span>
          <span class="day">05</span>
          <span class="num">全21件</span>
        </div>
        <div class="article-body">
          <span class="flag">まとめ</span>
          <h3>【2026年12月5日】抽選まとめ更新｜atmosの新着2件とポケカ再販の店頭抽選、ヨドバシの注文期限は今夜</h3>
          <p>atmosでスヌーピーのSuperSizeフィギュアとasics GEL-KAYANO 12.1が受付中に。イトーヨーカドーとエディオンのポケカ再販抽選を追加し、掲載は21件に。ヨドバシの注文期限は今夜23:59でした。</p>
          <span class="more">記事を読む →</span>
        </div>
      </a>
      <a class="article-card" href="articles/2026-12-04-lottery-summary.html">
        <div class="article-thumb" aria-hidden="true">
          <span class="ym">2026 / 12</span>
          <span class="day">04</span>
          <span class="num">全17件</span>
        </div>
        <div class="article-body">
          <span class="flag">まとめ</span>
          <h3>【2026年12月4日】抽選まとめ更新｜atmosの新着7足とプレバン ワンピカード再抽選、ヨドバシの注文期限は明日</h3>
          <p>atmosで一気に7足（サロモン・MERRELL・CONVERSE 2足・NB 990・KEEN・asics別注）が受付中に。プレミアムバンダイのワンピカード「世界最強の戦士」再抽選、明日締切のヨドバシ注文期限も整理しました。</p>
          <span class="more">記事を読む →</span>
        </div>
      </a>
      <a class="article-card" href="articles/2026-12-03-lottery-summary.html">
        <div class="article-thumb" aria-hidden="true">
          <span class="ym">2026 / 12</span>
          <span class="day">03</span>
          <span class="num">全12件</span>
        </div>
        <div class="article-body">
          <span class="flag">まとめ</span>
          <h3>【2026年12月3日】抽選まとめ更新｜魂ウェブ・atmosの新着5件を追加、本日締切2件と当選後の期限</h3>
          <p>新しく受付が始まった5件（S.H.Figuarts つば九郎・METAL BUILD ガンダムキュリオス・atmos 3件）を追加しました。本日締切の2件、終了した抽選でまだ間に合う当選者の注文期限、今週発売の一番くじも整理しています。</p>
          <span class="more">記事を読む →</span>
        </div>
      </a>
    </section>
    <section class="section" id="about">
      <div class="about-box">
        <h2>抽選ノートについて</h2>
        <p>「抽選ノート」は、限定品・新作ホビーの抽選情報を、締切だけでなく<strong>当選したあとの期限</strong>まで確認できる形でまとめる個人運営のサイトです。{VERIFIED.strftime('%Y年%-m月%-d日')}時点で、掲載{total}件すべてを各社の公式ページで確認しています。</p>
        <ul>
          <li><b>公式で確認した情報だけ:</b> 日付・価格・条件は各社公式ページの記載にもとづき、確認日を各カードに表示しています。</li>
          <li><b>未発表は「未発表」:</b> 結果発表日などが公表されていないものは、推測で埋めずに「未発表」と書いています。</li>
          <li><b>転売を目的とした案内はしません:</b> 定価で応募できる情報を整理するサイトです。各社が転売目的の応募を無効としている点も、そのままお伝えします。</li>
        </ul>
        <p class="callout"><b>ご注意：</b>抽選の期間・条件は予告なく変更されることがあります。応募の直前に、必ずリンク先の公式ページで最新の案内をご確認ください。当サイトは各社・各ブランドとは関係のない個人運営サイトです。</p>
        <p style="margin-top:14px;font-size:.8rem"><a href="about.html">サイトについて・編集方針を読む →</a></p>
      </div>
    </section>
  </div>

  <aside class="sidebar" aria-label="サイドバー">
    {ad_slot('ad-side', 'AdSense', '300×250')}

    <div class="side-box">
      <h2>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h10"/></svg>
        店舗から探す
      </h2>
      <ul class="shop-list" id="shopList">
{shop_btns}
      </ul>
    </div>

    <div class="side-box">
      <h2>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>
        締切カレンダー
      </h2>
      <ul class="cal-list">
{cal}
      </ul>
    </div>

    <div class="side-box">
      <h2>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 8v5l3 2"/></svg>
        更新情報
      </h2>
      <ul class="update-list">
        <li><time datetime="2027-01-02">1/2</time><span>新着16件を追加（カードラボ7店舗・池袋・博多マルイ・天王寺・イトーヨーカドー8店舗・お宝市番館三重・SuperKaBoS三国／wasse・こいこいトレカ・DMMマイカ新春・HOBBY BASE第2弾・ジョーシン・ミスターマックス・イオン九州・ガンダムベース入店抽選／大阪プレオープン・北国書林再販）。受付終了4件を整理し、掲載は{total}件に</span></li>
        <li><time datetime="2027-01-02">1/2</time><span>最新まとめを1/2版へ上書き更新（更新行を本文先頭に明記）</span></li>
        <li><time datetime="2026-12-31">12/31</time><span>新着17件を追加（ティアワン渋谷・浜松・プラスアルファ・SuperKaBoS敦賀／二の宮・KIRINオタロード・ふるいち高の原・福福トレカ・TSUTAYA築館・トレカオーシャン・なかよし久米川・りらい・カードボックス広島／オーサカ ワンピEB-06・麦わらストア熊本・ガンギ ワンピOP-01・北国書林辰口／カードショップEXの新春福袋）。受付終了10件を整理し、掲載は{total}件に</span></li>
        <li><time datetime="2026-12-31">12/31</time><span>最新まとめを12/31版へ上書き更新（更新行を本文先頭に明記）</span></li>
        <li><time datetime="2026-12-29">12/29</time><span>新着13件を追加（WonderGOO・新星堂・Ganryu各店 ポケカ30th・ふるいち 船橋／太田・トレカパーク横浜西口・MINT GAMES 心斎橋・HOBBY BASE オンライン・トレカダイス秋葉原・カードボックスヨコハマ本店／横浜西口・オレタン・ジラフル大阪日本橋・駿河屋高槻トレカ館・カードボックス正月福袋）。受付終了12件を整理し、掲載は{total}件に</span></li>
        <li><time datetime="2026-12-29">12/29</time><span>最新まとめを12/29版へ上書き更新（更新行を本文先頭に明記）</span></li>
        <li><time datetime="2026-12-26">12/26</time><span>新着12件を追加（ツルマイ模型 再販4キット・カードラボ 大宮／池袋／水戸・カードラボ甲府・カードボックス京都・ふるいち 熱田／仙台泉大沢／甲府昭和・ウェルプレイド西大寺 エーフィ・ブラッキー・ミント吉祥寺 新春抽選・福福トレカ・DMMマイカ 30th【本人確認枠】・SNKRS ショックス R419×コーテイズ）。受付終了10件を整理し、掲載は{total}件に</span></li>
        <li><time datetime="2026-12-26">12/26</time><span>最新まとめを12/26版へ上書き更新（更新行を本文先頭に明記）</span></li>
        <li><time datetime="2026-12-24">12/24</time><span>新着13件を追加（メガトレショップ フィギュア15商品・フルコンプ8店 ポケカ30th・イオン ストームエメラルダ・SNKRS Kobe 6・DMMマイカ福袋・ガンギ ロストアビス／ヤクト・ドーガ／SAO10th・カードラボ4店／キデイランド2店／カードボックス広島／TSUTAYA AZ岡南店の30th・タムタム岡山店 30MPアリス）。受付終了8件を整理し、掲載は{total}件に</span></li>
        <li><time datetime="2026-12-24">12/24</time><span>最新まとめを12/24版へ上書き更新（更新行を本文先頭に明記）</span></li>
        <li><time datetime="2026-12-22">12/22</time><span>新着12件を追加（プレバン HG ムラサメ改・魂ウェブ クウガ ライジングマイティ／ビートチェイサー2000・ガンダムベースお楽しみ袋2027と東京店1/1・2入店抽選・ガンギ2件・ツルマイ模型32点・30th CELEBRATION再販のカードラボ広島店／GIRAFULL・イオン ワンピEB-06・公式ショップ／デクスタ 神の支配OP-18）。受付終了9件を整理し、掲載は{total}件に</span></li>
        <li><time datetime="2026-12-22">12/22</time><span>最新まとめを12/22版へ上書き更新（更新行を本文先頭に明記）</span></li>
        <li><time datetime="2026-12-19">12/19</time><span>新着5件を追加（ホビステのポケカ「ハドウシーカー」再販・ホビーサーチのプラモ抽選37点・atmosのAJ4 OG PRM／キン肉マン別注／NB Lunar New Year）。受付終了3件を整理し、掲載は{total}件に</span></li>
        <li><time datetime="2026-12-19">12/19</time><span>最新まとめを12/19版へ上書き更新（更新行を本文先頭に明記）</span></li>
        <li><time datetime="2026-12-17">12/17</time><span>新着1件を追加（atmosのNIKE AIR DT PROTO '92・12/24 8:59締切）。受付終了8件を整理し、掲載は14件に</span></li>
        <li><time datetime="2026-12-17">12/17</time><span>最新まとめを固定URL（articles/latest.html）に移し、12/17版へ上書き更新（更新行を本文先頭に明記）</span></li>
        <li><time datetime="2026-12-15">12/15</time><span>新着12件を追加（イオンのポケカ2商品・ホビステの30th再販・ガンダムベース渋谷のアイテム抽選と入店抽選・atmosのTEKKEN×NIKE・SNKRSのAir Max 95・プレバンのトレカ4点とMGリバティアストレイ・ツルマイ模型の再販11キット）。終了9件を整理</span></li>
        <li><time datetime="2026-12-15">12/15</time><span>12/15のまとめ記事を公開（年末の締切・当選後の期限・今週のカレンダー・一番くじ）</span></li>
        <li><time datetime="2026-12-12">12/12</time><span>新着7件を追加（楽天ブックスのポケカ7商品・魂ウェブの仮面ライダークウガ事後抽選・ツルマイ模型2点・atmos 3足）。終了7件を整理し、掲載は{total}件に</span></li>
        <li><time datetime="2026-12-12">12/12</time><span>12/12のまとめ記事を公開（今日明日の締切・当選後の期限・今週のカレンダー）</span></li>
        <li><time datetime="2026-12-10">12/10</time><span>新着5件を追加（ガンプラ再販会議 秋 再販抽選会・硯×GUNPLA RG・ワンピOP-16・TSUTAYA錦糸町・しまむらパーク）。終了16件を整理</span></li>
        <li><time datetime="2026-12-08">12/08</time><span>新着7件を追加（DMMガンプラ再販抽選・ガンダムベース入店抽選・SNKRS・atmos 3足・TSUTAYA築館店）。掲載は29件に</span></li>
        <li><time datetime="2026-12-07">12/07</time><span>新着8件を追加（あみあみ・イオンスタイル・ガンギ・ツルマイ模型・プレバン ワンピ2次・ファミマ・atmos・mita）</span></li>
        <li><time datetime="2026-12-05">12/05</time><span>新着4件を追加（atmos 2件・イトーヨーカドー・エディオン）</span></li>
        <li><time datetime="2026-12-03">12/03</time><span>新着5件を追加（魂ウェブ2件・atmos 3件）</span></li>
        <li><time datetime="2026-12-02">12/02</time><span>受付中の抽選7件を公開（各社公式ページで確認）</span></li>
        <li><time datetime="2026-12-02">12/02</time><span>比較表・必要なもの早見表を追加</span></li>
        <li><time datetime="2026-12-02">12/02</time><span>初回まとめ記事を公開</span></li>
      </ul>
    </div>

    <div class="side-box">
      <h2>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3l9 4.5v5c0 5-3.8 8.2-9 9.5-5.2-1.3-9-4.5-9-9.5v-5L12 3z"/></svg>
        情報の見方
      </h2>
      <p class="notice"><b>掲載日は{VERIFIED.strftime('%Y年%-m月%-d日')}時点。</b>価格・期間・条件は変更されることがあります。応募前に必ず公式ページをご確認ください。「結果発表」が未発表のものは、推測で日付を書いていません。</p>
    </div>

    {ad_slot('ad-side tall', 'AdSense', '300×600')}
  </aside>
</div>"""


# ---------------------------------------------------------------
# 書き出し
# ---------------------------------------------------------------
def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", path, len(content), "bytes")


def build_index():
    title = f"{SITE}｜{SITE_SUB}"
    desc = ("いま応募できる限定品・新作ホビーの抽選を、締切・結果発表日・購入期限・必要な本人確認まで"
            "公式確認日つきで一覧化。ポケカ・ガンプラ・スニーカー・福袋の抽選カレンダーです。")
    extra = f"""
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "{SITE}",
  "alternateName": "抽選ノート｜限定品・新作ホビーの抽選＆再販カレンダー",
  "url": "{BASE_URL}",
  "description": "{desc}",
  "inLanguage": "ja"
}}
</script>
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "CollectionPage",
  "name": "{SITE}｜{SITE_SUB}",
  "url": "{BASE_URL}",
  "inLanguage": "ja",
  "isPartOf": {{ "@type": "WebSite", "url": "{BASE_URL}" }},
  "about": "限定品・新作ホビーの抽選情報"
}}
</script>"""
    write("index.html", layout(title, desc, index_main(), prefix="", active="list", canonical="", extra_head=extra))


def build_fragment_pages():
    pages = [
        # (fragment, out, title, desc, prefix, og_type, active)
        ("articles/latest.html", "articles/latest.html",
         "最新の抽選まとめ（2027年1月2日更新）｜抽選ノート｜限定品・新作ホビーの抽選＆再販カレンダー",
         "2027年1月2日更新：受付を終えた4件を整理し、カードラボ7店舗・池袋・博多マルイ・天王寺・イトーヨーカドー8店舗・お宝市番館三重・SuperKaBoS三国／wasse・こいこいトレカ・DMMマイカ新春・HOBBY BASE第2弾・ジョーシン・ミスターマックス・イオン九州・ガンダムベース入店抽選／大阪プレオープン・北国書林再販など16件を追加。応募できる抽選は46件です。1/2の締切と、1/3〜1/14までの抽選、当選後の注文・購入期限をまとめています。このページは固定URLで毎回上書き更新しています。",
         "../", "article", ""),
        ("about.html", "about.html",
         f"サイトについて・編集方針｜{SITE}",
         "抽選ノートの運営方針、情報の確認方法、編集方針、免責事項についてまとめています。",
         "", "website", "about"),
        ("privacy.html", "privacy.html",
         f"プライバシーポリシー｜{SITE}",
         "抽選ノートのプライバシーポリシー。広告配信（Google AdSense）、アクセス解析、Cookie の扱いについて記載しています。",
         "", "website", ""),
        ("terms.html", "terms.html",
         f"利用規約・免責事項｜{SITE}",
         "抽選ノートの利用規約と免責事項。掲載情報の扱い、禁止事項、著作権について記載しています。",
         "", "website", ""),
        ("contact.html", "contact.html",
         f"お問い合わせ｜{SITE}",
         "抽選ノートへのお問い合わせ方法についてのご案内です。掲載情報の訂正依頼もこちらから。",
         "", "website", ""),
        ("404.html", "404.html",
         f"ページが見つかりません｜{SITE}",
         "お探しのページは見つかりませんでした。抽選一覧はトップページからご覧いただけます。",
         "", "website", ""),
        ("articles/2026-12-15-lottery-summary.html", "articles/2026-12-15-lottery-summary.html",
         "【2026年12月15日】抽選まとめ更新｜年末のポケカはイオン・ホビステ、ガンプラはガンダムベースのアイテム抽選へ。新着はプレバンのトレカ4点とTEKKEN×NIKEなど12件",
         "2026年12月15日時点で応募を受け付けている抽選21件のうち、新たに追加した12件（イオンのポケカ再販・ホビーステーションの30th CELEBRATION・ガンダムベース渋谷のアイテム抽選と12/25・26の入店抽選・atmosのTEKKEN×NIKE・SNKRSのAir Max 95・プレバンのトレカ4点とMGリバティアストレイ・ツルマイ模型の再販11キット）と、今日明日で終わる4件、受付を終えた9件の当選者期限をまとめました。",
         "../", "article", ""),
        ("articles/2026-12-12-lottery-summary.html", "articles/2026-12-12-lottery-summary.html",
         "【2026年12月12日】抽選まとめ更新｜ポケカの抽選は楽天ブックスへ、新着は仮面ライダークウガ事後抽選とツルマイ模型・atmos 3足など7件",
         "2026年12月12日時点で応募を受け付けている抽選18件のうち、新たに追加した7件（楽天ブックスのポケカ7商品・魂ウェブの仮面ライダークウガ事後抽選・ツルマイ模型2点・atmos 3足）と、今日明日で終わる3件、受付を終えた7件の当選者期限をまとめました。",
         "../", "article", ""),
        ("articles/2026-12-10-lottery-summary.html", "articles/2026-12-10-lottery-summary.html",
         "【2026年12月10日】抽選まとめ更新｜SPACE JAMとワンピOP-18が今夜締切、新着はビルダーズノート・しまむらパーク・TSUTAYA錦糸町など5件",
         "2026年12月10日時点で応募を受け付けている抽選18件のうち、新たに追加した5件（ガンプラ再販会議 秋 再販抽選会・硯×GUNPLA RG・ワンピカードOP-16・TSUTAYA錦糸町の30th CELEBRATION・しまむらパークのポケカ5種）と、本日締切の3件、12月11日のatmos 3足、当選者の注文期限をまとめました。",
         "../", "article", ""),
        ("articles/2026-12-08-lottery-summary.html", "articles/2026-12-08-lottery-summary.html",
         "【2026年12月8日】抽選まとめ更新｜あみあみ・DMMの大型抽選が本日終了、ガンダムベース入店抽選とSNKRSのスペースジャムが新規",
         "2026年12月8日時点で応募を受け付けている抽選29件のうち、新たに追加した7件（DMMのガンプラ再販抽選・ガンダムベースの入店事前抽選・SNKRSのスペースジャム・atmos 3足・TSUTAYA築館店）と、本日締切のあみあみ・DMM、12月9日の3つの締切、当選者の注文期限をまとめました。",
         "../", "article", ""),
        ("articles/2026-12-07-lottery-summary.html", "articles/2026-12-07-lottery-summary.html",
         "【2026年12月7日】抽選まとめ更新｜ポケカ30周年の抽選が本日締切、あみあみ・イオン・ファミマの再販抽選がスタート",
         "2026年12月7日時点で応募を受け付けている抽選24件のうち、新たに追加した8件（あみあみ・イオンスタイル・ガンギ・ツルマイ模型・プレバン ワンピ2次・ファミマ・atmos・mita）と、本日締切のポケカ30周年、12月12日のスニーカー、今週発売の一番くじをまとめました。",
         "../", "article", ""),
        ("articles/2026-12-05-lottery-summary.html", "articles/2026-12-05-lottery-summary.html",
         "【2026年12月5日】抽選まとめ更新｜atmosの新着2件とポケカ再販の店頭抽選・今夜の注文期限",
         "2026年12月5日時点で応募を受け付けている抽選21件のうち、新たに追加した4件（atmos 2件・イトーヨーカドー・エディオン）と、今夜23:59のヨドバシ注文期限、12月12日のスニーカー、今日発売の一番くじをまとめました。",
         "../", "article", ""),
        ("articles/2026-12-04-lottery-summary.html", "articles/2026-12-04-lottery-summary.html",
         "【2026年12月4日】抽選まとめ更新｜atmosの新着7足とプレバン ワンピカード再抽選・明日の注文期限",
         "2026年12月4日時点で応募を受け付けている抽選17件のうち、新たに追加した8件（atmos 7足・プレミアムバンダイのワンピカード再抽選）と、終了した抽選でまだ間に合う注文期限、今週発売の一番くじをまとめました。",
         "../", "article", ""),
        ("articles/2026-12-03-lottery-summary.html", "articles/2026-12-03-lottery-summary.html",
         "【2026年12月3日】抽選まとめ更新｜新着5件（魂ウェブ・atmos）と本日締切2件・当選後の期限",
         "2026年12月3日時点で応募を受け付けている抽選12件のうち、新たに追加した5件と本日締切の2件、終了した抽選の当選者がまだ間に合う注文期限、今週発売の一番くじをまとめました。",
         "../", "article", ""),
        ("articles/2026-12-02-lottery-summary.html", "articles/2026-12-02-lottery-summary.html",
         "【2026年12月2日】いま応募できる抽選まとめ｜ポケカ30周年・ガンダムアシュタロン・エアジョーダン11など7件",
         "2026年12月2日時点で応募を受け付けている抽選7件を、締切・結果発表・購入期限・応募条件までまとめました。必要なもののチェックリストとよくある質問つき。",
         "../", "article", ""),
    ]
    for frag, out, title, desc, prefix, og_type, active in pages:
        src = os.path.join(ROOT, "tools", "pages", frag)
        with open(src, encoding="utf-8") as f:
            body = f.read()
        write(out, layout(title, desc, body, prefix=prefix, og_type=og_type, active=active,
                          canonical=out, og_image=(out != "404.html")))


def build_sitemap():
    """公開するHTMLを実際に走査して sitemap.xml を作る。

    URLをここに直書きすると、まとめ記事を追加しても sitemap に載せ忘れる。
    生成済みのファイル（index.html・articles/*.html・固定ページ）から組み立てる。
    """
    today = NOW.strftime("%Y-%m-%d")
    urls = [("", "1.0", "daily", today)]

    # 固定URLの最新まとめは、常に最新版へ上書きしているので優先度を高く固定する
    if os.path.exists(os.path.join(ROOT, "articles", "latest.html")):
        urls.append(("articles/latest.html", "0.9", "daily", today))

    articles_dir = os.path.join(ROOT, "articles")
    article_files = sorted(
        (f for f in os.listdir(articles_dir) if f.endswith(".html") and f != "latest.html"), reverse=True
    )
    for i, f in enumerate(article_files):
        m = re.match(r"(\d{4}-\d{2}-\d{2})", f)
        urls.append((f"articles/{f}", f"{max(0.8 - 0.1 * i, 0.3):.1f}", "yearly", m.group(1) if m else today))

    for f, pr in (("about.html", "0.4"), ("contact.html", "0.3"), ("privacy.html", "0.3"), ("terms.html", "0.3")):
        if os.path.exists(os.path.join(ROOT, f)):
            urls.append((f, pr, "weekly", today))

    body = "\n".join(
        f"""  <url>
    <loc>{BASE_URL}{p}</loc>
    <lastmod>{d}</lastmod>
    <changefreq>{cf}</changefreq>
    <priority>{pr}</priority>
  </url>""" for p, pr, cf, d in urls)
    write("sitemap.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{body}
</urlset>
""")


if __name__ == "__main__":
    build_index()
    build_fragment_pages()
    build_sitemap()
    print("done")
