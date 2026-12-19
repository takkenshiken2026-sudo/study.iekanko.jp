"""読み上げ音声（さくら徳次郎の声）を前もって作る。

サイトの読み上げボタンは、まず assets/voice/ の音声ファイルを流し、ファイルが無い文だけ端末の声（Web Speech）で読む。
このスクリプトは、生成済みのページから「読み上げる文」をすべて集め、まだ音声が無い文だけを音声ファイルにする。

  usage（リポジトリのルートで、build_shogaku.py の後に実行）:
    python3 scripts/build_voice.py            # 読み上げる文を数え、音声が足りない数を出す。v.json を書き直す
    python3 scripts/build_voice.py --gen      # 足りない音声を作る（Style-Bert-VITS2 が入った環境で。時間がかかる）
    python3 scripts/build_voice.py --gen --limit 150   # 150件だけ作って終わる（念のため区切って繰り返してもよい）
    python3 scripts/build_voice.py --prune    # どのページでも使っていない音声ファイルを消す

  ・声: Style-Bert-VITS2 の「さくら徳次郎」モデル（itoolsjp/Style-Bert-VITS2-Voice-Assets）。
        架空の合成音声から作られたモデルで、商用利用可・クレジット表記不要（モデル自体の販売・なりすまし等は禁止）。
  ・設定: 速さ length=1.22（ふつうより約15%ゆっくり）。ほかは既定値。
  ・ファイル名は「整えた文（taisaku.js の tidy() と同じ処理）」のハッシュ。文が変われば別のファイルになる。
    ハッシュと tidy() は taisaku.js の vkey()・tidy() とまったく同じにしておくこと（ずれると音声が鳴らず端末の声になる）。
  ・--gen には Style-Bert-VITS2 が要る（pip install style-bert-vits2。torch 2.5 系・transformers<4.50・numpy<2 で動作確認）。
"""
import argparse, glob, html, json, os, re, struct, subprocess, sys, tempfile
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "voice")
MANIFEST = os.path.join(OUT, "v.json")
MODEL_REPO, MODEL_DIR = "itoolsjp/Style-Bert-VITS2-Voice-Assets", "Sakura_Tokujiro/"
LENGTH = 1.22

# ---- taisaku.js の tidy() と同じ処理（JS の \s と同じ文字を空白とみなす） ----
WS = "[\t\n\v\f\r \u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff]"
READ_FIX = [("○", "まる"), ("●", "くろいまる"), ("★", "ほし"), ("▲", "さんかく"), (r"\?", "？"),
            ("[（(]", "、"), ("[）)]", "、"), ("上の", "うえの"), ("下の", "したの"), ("上から", "うえから"), ("下から", "したから"),
            ("絵", "え"), ("一番", "いちばん"), ("[「」]", "")]
JA = "\u3000-\u30ff\u4e00-\u9fff\uff01-\uff5e"
GAP = re.compile(f"([{JA}]){WS}+(?=[{JA}])")


def tidy(t):
    for a, b in READ_FIX:
        t = re.sub(a, b, t)
    t = re.sub(WS + "+", " ", t)
    t = GAP.sub(r"\1", t)
    t = re.sub(f"([、。！？]){WS}*、+", r"\1", t)
    t = re.sub(f"、{WS}*([。！？])", r"\1", t)
    t = re.sub(f"^(?:、|{WS})+", "", t)
    t = re.sub(f"、{WS}*$", "。", t)
    return re.sub(f"^{WS}+|{WS}+$", "", t)


def fnv(s, h):
    b = s.encode("utf-16-le")
    for c in struct.unpack(f"<{len(b) // 2}H", b):
        h = ((h ^ c) * 16777619) & 0xFFFFFFFF
    return h


def vkey(t):
    """taisaku.js の vkey() と同じ（UTF-16 の符号単位で FNV-1a を2通り）"""
    return f"{fnv(t, 2166136261):08x}{fnv(t, 0x6C62272E):08x}"


# ---- 生成済みページから読み上げる文を集める ----
class Grab(HTMLParser):
    """p.yomiage（中の span・button を除く）と p.story-text の文字を集める（textContent と同じ）"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.cur, self.depth, self.skip = [], None, 0, 0

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class", "") or ""
        if self.cur is None:
            if tag == "p" and cls.split() and cls.split()[0] in ("yomiage", "story-text"):
                self.cur, self.depth, self.kind = [], 1, cls.split()[0]
            return
        if tag in ("br", "img", "wbr"):
            return
        self.depth += 1
        if self.kind == "yomiage" and (tag in ("span", "button") or self.skip):
            self.skip += 1

    def handle_endtag(self, tag):
        if self.cur is None:
            return
        self.depth -= 1
        if self.skip:
            self.skip -= 1
        if self.depth == 0:
            self.out.append("".join(self.cur))
            self.cur = None

    def handle_data(self, d):
        if self.cur is not None and not self.skip:
            self.cur.append(d)


def page_texts():
    texts, nq = [], 0
    for f in sorted(glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True)):
        s = open(f, encoding="utf-8").read()
        if 'class="yomiage"' not in s and 'class="story-text"' not in s:
            continue
        g = Grab()
        g.feed(s)
        texts += g.out
        nq = max(nq, len(re.findall(r'<section class="q"', s)))
    return texts, nq


def fixed_texts(nq):
    """taisaku.js が声に出す決まった言葉（ほめる・はげます・おわりのことば）"""
    t = ["やったね！ せいかい！", "すごいね！ せいかい！", "せいかい！ よくできたね", "せいかい！", "せいかい！ よくできました",
         "おしいね！ もういちど", "ちがうみたい。もういちど！", "ぜんぶ できたね！", "ちからだめし おしまい！ よく がんばったね"]
    for n in range(1, max(nq, 30) + 1):
        t += [f"{n}もんのうち、{k}もん できたね" for k in range(n)]
    return t


def collect():
    raw, nq = page_texts()
    items = {}
    for r in raw + fixed_texts(nq):
        t = tidy(r)
        if t:
            items.setdefault(vkey(t), t)
    return items, raw


def write_manifest(items):
    have = sorted(k for k in items if os.path.exists(os.path.join(OUT, k + ".mp3")))
    os.makedirs(OUT, exist_ok=True)
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump({"voice": "Style-Bert-VITS2 さくら徳次郎", "k": have}, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    return have


def generate(items, limit, shard=None):
    import gc
    import numpy as np, soundfile as sf, torch
    from huggingface_hub import hf_hub_download
    from style_bert_vits2.constants import Languages
    from style_bert_vits2.nlp import bert_models
    from style_bert_vits2.tts_model import TTSModel
    torch.backends.mkldnn.enabled = False  # 有効のままだと、文の長さが変わるたびにメモリが増え続ける（切ると速さも約2倍）
    bert = "ku-nlp/deberta-v2-large-japanese-char-wwm"
    bert_models.load_model(Languages.JP, bert)
    bert_models.load_tokenizer(Languages.JP, bert)
    local = os.environ.get("VOICE_MODEL_DIR")  # 手元にモデルを置いたときはそのフォルダ（Sakura_Tokujiro.safetensors・config.json・style_vectors.npy）
    names = ("Sakura_Tokujiro.safetensors", "config.json", "style_vectors.npy")
    p = {n: os.path.join(local, n) if local else hf_hub_download(MODEL_REPO, MODEL_DIR + n) for n in names}
    m = TTSModel(model_path=p["Sakura_Tokujiro.safetensors"], config_path=p["config.json"], style_vec_path=p["style_vectors.npy"], device="cpu")
    todo = [(k, t) for k, t in sorted(items.items()) if not os.path.exists(os.path.join(OUT, k + ".mp3"))]
    if shard:  # "i/n"：n個に分けたうちのi番目だけ作る（並べて動かすとき）
        i, n = map(int, shard.split("/"))
        todo = [x for x in todo if int(x[0], 16) % n == i]
    if limit:
        todo = todo[:limit]
    os.makedirs(OUT, exist_ok=True)
    for i, (k, t) in enumerate(todo, 1):
        say = t.replace("\u2060", "")
        with torch.inference_mode():
            sr, a = m.infer(text=say, length=LENGTH)
        with tempfile.NamedTemporaryFile(suffix=".wav") as w:
            sf.write(w.name, a, sr)
            tmp = os.path.join(OUT, k + ".tmp.mp3")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w.name, "-ac", "1", "-ar", "24000", "-b:a", "40k",
                            "-map_metadata", "-1", tmp], check=True)
            os.replace(tmp, os.path.join(OUT, k + ".mp3"))
        if i % 25 == 0:
            gc.collect()
            print(f"  {i}/{len(todo)}", flush=True)
    return len(todo)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--prune", action="store_true")
    ap.add_argument("--shard", help="i/n（並べて動かすとき、n個に分けたうちのi番目だけ作る）")
    ap.add_argument("--dump", help="集めた文を JSON で書き出す（taisaku.js との突き合わせ用）")
    a = ap.parse_args()
    items, raw = collect()
    if a.dump:
        json.dump({"raw": sorted(set(raw)), "items": items}, open(a.dump, "w", encoding="utf-8"), ensure_ascii=False)
    if a.gen:
        print(f"作成: {generate(items, a.limit, a.shard)}件")
    if a.prune:
        n = 0
        for f in glob.glob(os.path.join(OUT, "*.mp3")):
            if os.path.basename(f)[:-4] not in items:
                os.remove(f)
                n += 1
        print(f"使っていない音声を削除: {n}件")
    have = write_manifest(items)
    chars = sum(len(t) for t in items.values())
    print(f"読み上げる文: {len(items)}件（{chars}字）／音声あり: {len(have)}件／足りない: {len(items) - len(have)}件")


if __name__ == "__main__":
    main()
