"""45 Brain 瞬間暗算（anzan）の紹介ショート。45 Play の撮影スタジオ（play/tools/shorts/studio.py）を借りる。
準備：python3 -m http.server 8770 --directory ~/projects/45tools ／ python3 -m http.server 8771 --directory ~/projects/45tools/play/tools/shorts
使い方：python3 anzan_short.py ja|en|zh-Hant   （BGM=曲.mp3 でBGM入り）
"""
import asyncio, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "play", "tools", "shorts"))
import studio
studio.APP = APP = "http://localhost:8770/brain/"
studio.HERE = HERE  # 出力は brain/tools/shorts/out
from studio import Studio

COL = "#D23F8C"
NAME = {"ja": "瞬間暗算", "en": "Flash Math", "zh-Hant": "閃電心算"}
TAG = {"ja": "次々に出る数、たせる？", "en": "Can you add them in a flash?", "zh-Hant": "閃過的數字，加得出來嗎？"}
END = {"ja": ("無料・広告なし・インストール不要", ["勉強のあいまに", "20級〜20段"], "毎週水曜、新しいゲームが増えます"),
       "en": ("Free · No ads · No install", ["Quick study breaks", "40 levels"], "A new game every Wednesday"),
       "zh-Hant": ("免費・無廣告・免安裝", ["讀書的空檔", "20級〜20段"], "每週三新增遊戲")}
L = {
 "ja": ["45 Brain、瞬間暗算。次々に出る数、頭の中でたせる？", "20級から20段まで、40段階。やさしい級は、そろばんの玉で出ます。",
        "級が上がると、2けた、3けた。どんどん速くなります。", "級を判定では、1問正解で次の級へ。ライフ5つで、今の実力が分かります。",
        "10段は、3けたの数15個を、たった3秒。見えますか？", "45 Brain。無料・広告なしで、ブラウザですぐ遊べます。"],
 "en": ["45 Brain: Flash Math. Numbers flash by. Can you add them in your head?", "Forty levels, from Kyu 20 to Dan 20. The easiest ones show abacus beads.",
        "Higher levels use two- and three-digit numbers, faster and faster.", "In Find my level, each right answer moves you up. Five lives show your level.",
        "Dan 10: fifteen three-digit numbers in just three seconds. Can you see them?", "45 Brain. Free, no ads, right in your browser."],
 "zh-Hant": ["45 Brain，閃電心算。接連閃過的數字，你能在腦中加起來嗎？", "從20級到20段，共40個等級。最簡單的等級會出現算盤珠。",
        "等級越高，就變成兩位數、三位數，而且越來越快。", "判定等級模式，每答對一題就升一級。用5條命測出你的實力。",
        "10段是15個三位數，只有3秒。看得清楚嗎？", "45 Brain，免費、無廣告，用瀏覽器馬上就能玩。"],
}


async def flash_and_answer(s, right=True):
    """数が出終わるまで進めて、キーで答える"""
    while await s.js("__b.MODS.anzan.st.phase") == "flash":
        await s.tick()
    await s.hold(0.3)
    total = await s.js("__b.MODS.anzan.st.sum")
    await s.keys(str(total if right else total + 1), gap=0.12)
    await s.tap('#dock [data-k="ok"]', after=1.0)


async def run(lang, bgm=None):
    T = L[lang]
    async with Studio(f"anzan_{lang}", lang, COL) as s:
        await s.stage("document.querySelector('#top .chip').innerHTML='<i>45</i>Brain'")
        await s.stage(f"__app({json.dumps(APP + '?preview=1')})"); await s.page.clock.run_for(1500); await s.page.wait_for_timeout(1200)
        tile = await s.page.frame(name="app").evaluate("TILE['anzan']")
        await s.stage("__app('about:blank')")
        # タイトル
        await s.scene("title")
        await s.stage(f"__card({json.dumps(f'<div class=chip><i>45</i>Brain</div><div class=tile>{tile}</div><div class=big>{NAME[lang]}</div><div class=tag>{TAG[lang]}</div>')})")
        await s.say(T[0], caption=""); await s.wait_speech(0.3)
        await s.stage(f"__card(''); __title({json.dumps(NAME[lang])}); __finger(true)")
        await s.stage(f"__app({json.dumps(APP + '?preview=1#anzan')})")
        await s.page.clock.run_for(1500); await s.page.wait_for_timeout(1500)
        await s.page.frame(name="app").wait_for_selector('[data-pane="anzan"].act', timeout=15000)
        await s.js("(()=>{const m=__b.MODS.anzan; Object.assign(m.s,{md:'test',lv:0,an:'in',js:'0'}); m.save(); m.refresh();})()")
        # 20級：そろばんの玉
        await s.scene("kyu20")
        await s.say(T[1]); await s.hold(0.6)
        await s.tap('#dock [data-act="start"]', after=0.2)
        await flash_and_answer(s)
        await s.wait_speech(0.2)
        # 10級：2けた
        await s.scene("kyu10")
        await s.js("__b.MODS.anzan.quit()")
        await s.say(T[2])
        await s.js("__b.MODS.anzan.start('test',10)")
        await flash_and_answer(s)
        await s.wait_speech(0.2)
        # 級を判定：ライフ
        await s.scene("judge")
        await s.js("__b.MODS.anzan.quit()")
        await s.js("(()=>{const m=__b.MODS.anzan; m.s.md='judge'; m.refresh();})()")
        await s.say(T[3]); await s.hold(1.4)
        await s.js("__b.MODS.anzan.start('judge',10)")
        await flash_and_answer(s, right=True)
        await s.hold(0.4)
        await flash_and_answer(s, right=False)
        await s.wait_speech(0.3)
        # 10段：3けた15口3秒
        await s.scene("dan10")
        await s.js("__b.MODS.anzan.quit()")
        await s.say(T[4]); await s.hold(1.0)
        await s.js("__b.MODS.anzan.start('test',29)")
        await flash_and_answer(s)
        await s.wait_speech(0.4)
        await s.js("__b.MODS.anzan.quit()")
        # 終わり
        await s.scene("end")
        await s.stage("__finger(false); __cap('')")
        x, pills, wk = END[lang]
        html = (f'<div class=chip><i>45</i>Brain</div><div class=tag>{x}</div><div class=url>45tools.github.io/brain</div>'
                f'<div class=pills>{"".join(f"<span>{p}</span>" for p in pills)}</div><div class=small>{wk}</div>')
        await s.stage(f"__card({json.dumps(html)})")
        await s.say(T[-1], caption=""); await s.wait_speech(0.8)
    return s.finish(bgm)


if __name__ == "__main__":
    print(asyncio.run(run(sys.argv[1], os.environ.get("BGM"))))
