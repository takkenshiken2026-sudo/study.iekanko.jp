"""練習問題用の絵（すべて自作のSVG。外部の素材は使わない）。

各関数は 100x100 の枠に描く SVG 要素の文字列を返す。
use(name, x, y, size) で、好きな位置・大きさに置ける。
白黒で印刷しても形で見分けられるよう、輪郭線を太めにしている。
"""
S = 'stroke="#333" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'


def _apple():
    return (f'<path d="M50 30 C30 18 12 32 16 55 C20 80 38 92 50 84 C62 92 80 80 84 55 C88 32 70 18 50 30Z" fill="#e5484d" {S}/>'
            f'<path d="M50 30 C50 22 52 16 56 10" fill="none" {S}/>'
            f'<path d="M54 20 C62 10 74 12 76 16 C70 22 60 24 54 20Z" fill="#46a758" {S}/>')


def _mikan():
    return (f'<circle cx="50" cy="56" r="34" fill="#f76b15" {S}/>'
            f'<path d="M44 24 C46 18 54 18 56 24" fill="#46a758" {S}/>'
            '<circle cx="40" cy="48" r="2.5" fill="#333"/><circle cx="60" cy="58" r="2.5" fill="#333"/><circle cx="48" cy="70" r="2.5" fill="#333"/>')


def _budou():
    c = [(38, 36), (62, 36), (50, 50), (26, 50), (74, 50), (38, 64), (62, 64), (50, 78)]
    return (f'<path d="M50 30 L50 14" fill="none" {S}/>' +
            "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="#8e4ec6" {S}/>' for x, y in c))


def _banana():
    return (f'<path d="M16 26 C18 72 56 94 90 70 C94 66 90 60 84 62 C58 70 40 56 38 24 C38 16 16 16 16 26Z" fill="#ffd60a" {S}/>'
            f'<path d="M22 20 L18 12" fill="none" {S}/>')


def _ichigo():
    dots = [(40, 50), (58, 48), (50, 62), (38, 66), (62, 64), (50, 76)]
    return (f'<path d="M20 38 C20 28 80 28 80 38 C80 60 62 86 50 90 C38 86 20 60 20 38Z" fill="#e5484d" {S}/>'
            f'<path d="M30 32 L38 22 L46 30 L54 20 L62 30 L72 24 L70 34 Z" fill="#46a758" {S}/>' +
            "".join(f'<ellipse cx="{x}" cy="{y}" rx="2" ry="3" fill="#ffe08a"/>' for x, y in dots))


def _ninjin():
    return (f'<path d="M34 34 L66 34 L52 92 C51 95 49 95 48 92 Z" fill="#f76b15" {S}/>'
            f'<path d="M50 34 L40 12 M50 34 L50 10 M50 34 L60 12" fill="none" stroke="#46a758" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M42 52 L50 52 M46 68 L54 68" fill="none" {S}/>')


def _ball():
    return (f'<circle cx="50" cy="50" r="38" fill="#fff" {S}/>'
            f'<path d="M14 40 C38 50 62 50 86 40 M14 60 C38 70 62 70 86 60" fill="none" stroke="#0090ff" stroke-width="7"/>'
            f'<circle cx="50" cy="50" r="38" fill="none" {S}/>')


def _kasa():
    return (f'<path d="M10 52 C14 22 86 22 90 52 C82 46 74 46 70 52 C64 46 56 46 50 52 C44 46 36 46 30 52 C26 46 18 46 10 52Z" fill="#0090ff" {S}/>'
            f'<path d="M50 52 L50 82 C50 92 36 92 36 82" fill="none" {S}/><path d="M50 22 L50 16" fill="none" {S}/>')


def _boushi():
    return (f'<path d="M28 64 C26 30 74 30 72 64 Z" fill="#ffd60a" {S}/>'
            f'<path d="M12 66 C30 58 70 58 88 66 C70 76 30 76 12 66Z" fill="#ffd60a" {S}/>'
            f'<path d="M28 58 C42 54 58 54 72 58" fill="none" stroke="#e5484d" stroke-width="6"/>')


def _hon():
    return (f'<path d="M50 28 C40 20 22 20 12 24 L12 80 C22 76 40 76 50 84 Z" fill="#fff" {S}/>'
            f'<path d="M50 28 C60 20 78 20 88 24 L88 80 C78 76 60 76 50 84 Z" fill="#fff" {S}/>'
            f'<path d="M20 38 L40 38 M20 50 L40 50 M60 38 L80 38 M60 50 L80 50" fill="none" stroke="#999" stroke-width="3"/>')


def _koppu():
    return (f'<path d="M24 22 L76 22 L68 88 L32 88 Z" fill="#fff" {S}/>'
            f'<path d="M27 46 L73 46 L68 88 L32 88 Z" fill="#7cc4fa" {S}/>')


def _hana():
    return (f'<path d="M50 56 L50 92" fill="none" stroke="#46a758" stroke-width="6"/>'
            f'<path d="M50 80 C38 70 28 72 24 76 C32 84 42 84 50 80Z" fill="#46a758" {S}/>'
            f'<path d="M30 24 L40 36 L50 20 L60 36 L70 24 L70 46 C70 58 30 58 30 46 Z" fill="#e93d82" {S}/>')


def _ki():
    return (f'<rect x="42" y="58" width="16" height="32" fill="#a1662f" {S}/>'
            f'<circle cx="50" cy="40" r="30" fill="#46a758" {S}/>')


def _hoshi():
    return f'<path d="M50 10 L61 38 L91 39 L67 57 L76 87 L50 69 L24 87 L33 57 L9 39 L39 38 Z" fill="#ffd60a" {S}/>'


def _sakana():
    return (f'<path d="M12 50 C30 24 62 24 76 50 C62 76 30 76 12 50Z" fill="#7cc4fa" {S}/>'
            f'<path d="M74 50 L92 34 L92 66 Z" fill="#7cc4fa" {S}/>'
            '<circle cx="30" cy="46" r="4" fill="#333"/>')


def _fusen():
    return (f'<ellipse cx="50" cy="40" rx="26" ry="30" fill="#e5484d" {S}/>'
            f'<path d="M46 70 L54 70 L50 76 Z" fill="#e5484d" {S}/>'
            f'<path d="M50 76 C42 84 58 88 50 96" fill="none" {S}/>')


def _onigiri():
    return (f'<path d="M50 14 C60 14 90 70 84 80 C78 90 22 90 16 80 C10 70 40 14 50 14Z" fill="#fff" {S}/>'
            f'<rect x="34" y="60" width="32" height="26" fill="#333"/>')


def _kuruma():
    return (f'<path d="M10 66 L10 50 L26 48 L36 30 L68 30 L80 48 L90 52 L90 66 Z" fill="#0090ff" {S}/>'
            f'<path d="M40 36 L64 36 L72 48 L34 48 Z" fill="#fff" {S}/>'
            f'<circle cx="30" cy="68" r="10" fill="#333" {S}/><circle cx="72" cy="68" r="10" fill="#333" {S}/>')


def _usagi():
    return (f'<ellipse cx="38" cy="26" rx="8" ry="20" fill="#fff" {S}/><ellipse cx="62" cy="26" rx="8" ry="20" fill="#fff" {S}/>'
            f'<ellipse cx="38" cy="28" rx="3" ry="12" fill="#f5a3b6"/><ellipse cx="62" cy="28" rx="3" ry="12" fill="#f5a3b6"/>'
            f'<circle cx="50" cy="62" r="28" fill="#fff" {S}/>'
            '<circle cx="40" cy="58" r="3.5" fill="#333"/><circle cx="60" cy="58" r="3.5" fill="#333"/>'
            '<ellipse cx="50" cy="68" rx="4" ry="3" fill="#e93d82"/>')


def _kuma():
    return (f'<circle cx="24" cy="30" r="12" fill="#a1662f" {S}/><circle cx="76" cy="30" r="12" fill="#a1662f" {S}/>'
            f'<circle cx="50" cy="54" r="34" fill="#a1662f" {S}/>'
            f'<ellipse cx="50" cy="66" rx="14" ry="11" fill="#e8c9a0" {S}/>'
            '<circle cx="38" cy="48" r="4" fill="#333"/><circle cx="62" cy="48" r="4" fill="#333"/>'
            '<ellipse cx="50" cy="62" rx="5" ry="3.5" fill="#333"/>')


def _neko():
    return (f'<path d="M20 40 L22 10 L44 28 Z" fill="#ffb224" {S}/><path d="M80 40 L78 10 L56 28 Z" fill="#ffb224" {S}/>'
            f'<circle cx="50" cy="56" r="32" fill="#ffb224" {S}/>'
            '<circle cx="38" cy="52" r="4" fill="#333"/><circle cx="62" cy="52" r="4" fill="#333"/>'
            f'<path d="M46 62 L54 62 L50 67 Z" fill="#333"/>'
            f'<path d="M20 60 L36 64 M20 70 L36 68 M80 60 L64 64 M80 70 L64 68" fill="none" stroke="#333" stroke-width="2"/>')


def _inu():
    return (f'<circle cx="50" cy="54" r="30" fill="#fff" {S}/>'
            f'<path d="M24 30 C10 34 10 62 20 66 C28 60 30 44 30 34 Z" fill="#a1662f" {S}/>'
            f'<path d="M76 30 C90 34 90 62 80 66 C72 60 70 44 70 34 Z" fill="#a1662f" {S}/>'
            '<circle cx="40" cy="50" r="4" fill="#333"/><circle cx="60" cy="50" r="4" fill="#333"/>'
            '<ellipse cx="50" cy="64" rx="6" ry="4.5" fill="#333"/>')


def _tori():
    return (f'<ellipse cx="46" cy="56" rx="32" ry="24" fill="#ffd60a" {S}/>'
            f'<circle cx="66" cy="38" r="16" fill="#ffd60a" {S}/>'
            f'<path d="M80 36 L94 40 L80 44 Z" fill="#f76b15" {S}/>'
            '<circle cx="70" cy="34" r="3" fill="#333"/>'
            f'<path d="M30 52 C40 62 52 62 56 52" fill="none" {S}/>')


def _taiyou():
    rays = "".join(f'<path d="M50 50 L{50 + 44 * c:.1f} {50 + 44 * s:.1f}" stroke="#f76b15" stroke-width="5" stroke-linecap="round"/>'
                   for c, s in [(1, 0), (.707, .707), (0, 1), (-.707, .707), (-1, 0), (-.707, -.707), (0, -1), (.707, -.707)])
    return rays + f'<circle cx="50" cy="50" r="26" fill="#ffd60a" {S}/>'


def _ame():
    return (f'<path d="M22 50 C10 50 10 32 24 32 C26 18 46 14 52 26 C60 16 80 20 78 34 C92 36 90 50 78 50 Z" fill="#c1c8cd" {S}/>'
            '<path d="M30 60 L26 72 M50 60 L46 72 M70 60 L66 72 M40 78 L36 90 M60 78 L56 90" stroke="#0090ff" stroke-width="5" stroke-linecap="round"/>')


def _yukidaruma():
    return (f'<circle cx="50" cy="68" r="24" fill="#fff" {S}/><circle cx="50" cy="32" r="18" fill="#fff" {S}/>'
            f'<path d="M34 20 L66 20 L60 6 L40 6 Z" fill="#e5484d" {S}/>'
            '<circle cx="44" cy="30" r="2.5" fill="#333"/><circle cx="56" cy="30" r="2.5" fill="#333"/>'
            '<path d="M50 35 L58 38 L50 40 Z" fill="#f76b15"/>'
            '<circle cx="50" cy="62" r="3" fill="#333"/><circle cx="50" cy="74" r="3" fill="#333"/>')


def _momiji():
    return (f'<path d="M50 10 L56 34 L76 22 L66 44 L90 46 L68 58 L78 78 L56 66 L50 90 L44 66 L22 78 L32 58 L10 46 L34 44 L24 22 L44 34 Z" fill="#e5484d" {S}/>'
            f'<path d="M50 66 L50 96" stroke="#a1662f" stroke-width="5"/>')


def _kaki():
    return (f'<path d="M14 54 C14 30 86 30 86 54 C86 80 14 80 14 54Z" fill="#f76b15" {S}/>'
            f'<path d="M30 36 L40 28 L50 36 L60 28 L70 36 L60 42 L40 42 Z" fill="#46a758" {S}/>'
            f'<path d="M50 30 L50 18" fill="none" {S}/>')


def _suika():
    return (f'<path d="M8 40 L92 40 C92 66 72 86 50 86 C28 86 8 66 8 40Z" fill="#46a758" {S}/>'
            f'<path d="M14 40 L86 40 C86 62 70 78 50 78 C30 78 14 62 14 40Z" fill="#e5484d"/>'
            '<ellipse cx="36" cy="52" rx="2" ry="3.5" fill="#333"/><ellipse cx="50" cy="60" rx="2" ry="3.5" fill="#333"/><ellipse cx="64" cy="52" rx="2" ry="3.5" fill="#333"/>'
            f'<path d="M8 40 L92 40" fill="none" {S}/>')


def _kutsu():
    return (f'<path d="M14 40 L40 40 L42 54 C60 56 86 60 88 74 L88 80 L14 80 Z" fill="#e5484d" {S}/>'
            f'<path d="M14 72 L88 72" fill="none" {S}/>')


def _enpitsu():
    return (f'<path d="M18 82 L26 62 L72 16 L84 28 L38 74 Z" fill="#ffd60a" {S}/>'
            f'<path d="M18 82 L26 62 L38 74 Z" fill="#e8c9a0" {S}/><path d="M18 82 L21 75 L25 79 Z" fill="#333"/>')


def _tomato():
    return (f'<circle cx="50" cy="56" r="34" fill="#e5484d" {S}/>'
            f'<path d="M34 28 L42 32 L50 22 L58 32 L66 28 L62 38 L50 36 L38 38 Z" fill="#46a758" {S}/>')


def _nasu():
    return (f'<path d="M40 30 C22 40 14 72 30 86 C46 98 70 88 72 66 C74 50 66 40 58 30 Z" fill="#8e4ec6" {S}/>'
            f'<path d="M36 32 C42 20 60 20 64 32 C56 36 44 36 36 32Z" fill="#46a758" {S}/>'
            f'<path d="M50 22 L52 10" fill="none" {S}/>')


def _daikon():
    return (f'<path d="M36 34 L64 34 C66 60 58 84 50 94 C42 84 34 60 36 34Z" fill="#fff" {S}/>'
            f'<path d="M50 34 C40 20 34 14 30 6 M50 34 C50 20 50 12 50 4 M50 34 C60 20 66 14 70 6" fill="none" stroke="#46a758" stroke-width="7" stroke-linecap="round"/>')


def _densha():
    return (f'<rect x="10" y="24" width="80" height="50" rx="12" fill="#46a758" {S}/>'
            f'<rect x="18" y="32" width="18" height="16" rx="2" fill="#fff" {S}/><rect x="41" y="32" width="18" height="16" rx="2" fill="#fff" {S}/><rect x="64" y="32" width="18" height="16" rx="2" fill="#fff" {S}/>'
            f'<path d="M10 60 L90 60" fill="none" stroke="#ffd60a" stroke-width="5"/>'
            f'<circle cx="28" cy="78" r="7" fill="#333"/><circle cx="72" cy="78" r="7" fill="#333"/>'
            f'<path d="M4 88 L96 88" fill="none" {S}/>')


def _hikouki():
    return (f'<path d="M10 50 C10 44 80 42 90 50 C80 58 10 56 10 50Z" fill="#fff" {S}/>'
            f'<path d="M44 48 L30 18 L40 18 L64 48 Z M44 52 L30 82 L40 82 L64 52 Z" fill="#7cc4fa" {S}/>'
            f'<path d="M14 48 L8 34 L16 34 L24 47 Z" fill="#7cc4fa" {S}/>')


def _fune():
    return (f'<path d="M10 58 L90 58 L76 80 L24 80 Z" fill="#e5484d" {S}/>'
            f'<path d="M50 58 L50 14" fill="none" {S}/><path d="M52 16 L80 50 L52 50 Z" fill="#fff" {S}/>'
            f'<path d="M6 90 C16 84 26 96 36 90 C46 84 56 96 66 90 C76 84 86 96 94 90" fill="none" stroke="#0090ff" stroke-width="4"/>')


def _hasami():
    return (f'<path d="M40 52 L78 12 M60 52 L22 12" fill="none" stroke="#333" stroke-width="7" stroke-linecap="round"/>'
            f'<circle cx="34" cy="70" r="14" fill="none" stroke="#e5484d" stroke-width="8"/><circle cx="66" cy="70" r="14" fill="none" stroke="#e5484d" stroke-width="8"/>')


def _chouchou():
    return (f'<path d="M50 50 C30 16 6 24 12 46 C16 58 34 56 50 50Z" fill="#ffd60a" {S}/>'
            f'<path d="M50 50 C70 16 94 24 88 46 C84 58 66 56 50 50Z" fill="#ffd60a" {S}/>'
            f'<path d="M50 52 C36 60 24 80 36 84 C44 86 48 70 50 52Z" fill="#ffd60a" {S}/>'
            f'<path d="M50 52 C64 60 76 80 64 84 C56 86 52 70 50 52Z" fill="#ffd60a" {S}/>'
            f'<path d="M50 34 L50 80" stroke="#333" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M50 34 C46 24 42 20 38 18 M50 34 C54 24 58 20 62 18" fill="none" {S}/>')


def _tebukuro():
    return (f'<path d="M30 86 L30 50 C22 46 18 38 24 34 C30 30 34 40 34 40 L34 22 C34 14 44 14 44 22 L44 36 L46 16 C46 8 56 8 56 16 L56 36 L58 20 C58 12 68 12 68 20 L68 40 L70 28 C70 20 80 20 80 28 L78 60 C76 74 70 80 70 86 Z" fill="#e5484d" {S}/>'
            f'<rect x="28" y="80" width="44" height="12" rx="3" fill="#fff" {S}/>')


ICONS = {
    "りんご": _apple, "みかん": _mikan, "ぶどう": _budou, "バナナ": _banana, "いちご": _ichigo, "にんじん": _ninjin,
    "かき": _kaki, "すいか": _suika, "おにぎり": _onigiri,
    "ボール": _ball, "かさ": _kasa, "ぼうし": _boushi, "ほん": _hon, "コップ": _koppu, "くつ": _kutsu, "えんぴつ": _enpitsu,
    "はな": _hana, "き": _ki, "ほし": _hoshi, "さかな": _sakana, "ふうせん": _fusen, "くるま": _kuruma,
    "うさぎ": _usagi, "くま": _kuma, "ねこ": _neko, "いぬ": _inu, "とり": _tori,
    "たいよう": _taiyou, "あめ": _ame, "ゆきだるま": _yukidaruma, "もみじ": _momiji,
    "トマト": _tomato, "なす": _nasu, "だいこん": _daikon, "でんしゃ": _densha, "ひこうき": _hikouki, "ふね": _fune,
    "はさみ": _hasami, "ちょうちょ": _chouchou, "てぶくろ": _tebukuro,
}

# 名前の読み（言語の問題で使う。小さい「ゃゅょっ」や「ー」をふくむ名前は、音の数の問題に使わない）
YOMI = {"りんご": "りんご", "みかん": "みかん", "ぶどう": "ぶどう", "バナナ": "ばなな", "いちご": "いちご", "にんじん": "にんじん",
        "かき": "かき", "すいか": "すいか", "おにぎり": "おにぎり", "かさ": "かさ", "ぼうし": "ぼうし", "ほん": "ほん",
        "コップ": "こっぷ", "くつ": "くつ", "えんぴつ": "えんぴつ", "はな": "はな", "ほし": "ほし", "さかな": "さかな",
        "ふうせん": "ふうせん", "くるま": "くるま", "うさぎ": "うさぎ", "くま": "くま", "ねこ": "ねこ", "いぬ": "いぬ", "とり": "とり",
        "ゆきだるま": "ゆきだるま", "もみじ": "もみじ", "トマト": "とまと", "なす": "なす", "だいこん": "だいこん",
        "でんしゃ": "でんしゃ", "ひこうき": "ひこうき", "ふね": "ふね", "はさみ": "はさみ", "ちょうちょ": "ちょうちょ", "てぶくろ": "てぶくろ"}

# 数える問題に向くもの（形がはっきりしていて、重ねずに並べやすいもの）
COUNTABLE = ["りんご", "みかん", "いちご", "ボール", "ほし", "さかな", "はな", "ふうせん", "とり", "おにぎり", "かき", "くつ"]

COLORS = {"あか": "#e5484d", "あお": "#0090ff", "きいろ": "#ffd60a", "みどり": "#46a758", "ピンク": "#e93d82",
          "むらさき": "#8e4ec6", "ちゃいろ": "#a1662f", "オレンジ": "#f76b15", "しろ": "#ffffff", "くろ": "#333333"}


def use(name, x, y, size):
    """name の絵を、左上 (x, y)・一辺 size の正方形に置く"""
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 100:.3f})">{ICONS[name]()}</g>'


def color_dot(color, x, y, size):
    return f'<circle cx="{x + size / 2:.1f}" cy="{y + size / 2:.1f}" r="{size * .4:.1f}" fill="{COLORS[color]}" {S}/>'
