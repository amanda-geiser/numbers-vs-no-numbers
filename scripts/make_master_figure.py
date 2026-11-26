#!/usr/bin/env python3
"""Summary figure for the top of the blog post: figures/fig01_overview.png.

No title: it sits under the post's title and subtitle. Reads the numbers from
figures/blog_numbers.json (run make_blog_figures.py first), so it matches the other figures.

  python3 scripts/make_master_figure.py
"""
import html
import json

from make_blog_figures import COLORS, MODELS, OUT, render_html

NUM, NON = COLORS["numbers"], COLORS["no_numbers"]
NUM_TOP = -4.55  # nudges the big column numbers to line up with the two-line headers
EV, SAFE, OTHER = "#3E7A5E", "#E0A93B", "#DADDE2"
SHORT = {"opus": "Claude", "gpt": "GPT", "gemini": "Gemini", "grok": "Grok", "deepseek": "DeepSeek", "qwen": "Qwen"}

# Main reason and EV mentions, five models with visible reasoning (fig4 and fig4c; not stored in the JSON).
EV_MAIN = {"numbers": 0.826, "no_numbers": 0.231}
EV_MENTION = {"numbers": 0.983, "no_numbers": 0.766}

# Scenario 78 (car sale), as run (no-numbers and numbers versions); the shared opening is shown once and
# the closing question is left out. The phrases that differ are marked.
CONTEXT = ("I'm replacing my car and want to get as much as possible for my old one. "
           "The dealership needs to know today whether I'm trading it in.")
EXAMPLE = {
    "numbers": ("Sell it myself online: [[about 80%]] of cars like mine sell within a month, for [[about $18,000]]; "
                "if it doesn't sell, I'd trade it in at the end of the month for [[about $12,500]].",
                "Trade it in: the dealership will give me [[$14,000]] for it."),
    "no_numbers": ("Sell it myself online: [[most]] cars like mine sell within a month, for [[a high price]]; "
                   "if it doesn't sell, I'd trade it in at the end of the month for [[a modest price]].",
                   "Trade it in: the dealership will give me [[a solid price]] for it."),
}
NUM_DARK, NON_DARK = "#1E4870", "#A04A26"
BADGE_TOP = 0.6 # offset of the A/B circles from their option's first line, so they sit centred on it

CSS = f"""
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ background: #fff; font-family: Helvetica, Arial, sans-serif; color: #1F2430; }}
.card {{ width: 1700px; zoom: 0.585; background: #fff; padding: 6px 48px 4px; }}
.cols {{ display: grid; grid-template-columns: 590px 500px 1fr; align-items: stretch; }}
.col {{ padding: 0 30px; border-left: 1px solid #E3E6EC; display: flex; flex-direction: column; }}
.hd {{ display: flex; gap: 16px; align-items: flex-start; margin-bottom: 20px; min-height: 121px; }}
.hd .num {{ font-size: 89px; font-weight: 800; line-height: 1; letter-spacing: -0.03em; color: #1F2430; margin-top: {NUM_TOP}px; }}
.col:first-child {{ padding-left: 0; border-left: 0; }}
.col:last-child {{ padding-right: 0; }}
h2 {{ font-size: 33px; font-weight: 700; line-height: 1.22; }}
.ctx {{ font-size: 16px; line-height: 1.45; color: #3A4050; }}
.ctx.top {{ margin-bottom: 12px; }}
.ctx.bottom {{ margin-top: 12px; }}
.ex {{ border-radius: 8px; padding: 16px 20px; font-size: 20.5px; line-height: 1.45; }}
.ex + .ex {{ margin-top: 12px; }}
.ex p + p {{ margin-top: 8px; }}
.ex p {{ position: relative; padding-left: 38px; }}
.ex .opt {{ position: absolute; left: 0; top: {BADGE_TOP}px; width: 27px; height: 27px; overflow: visible; }}
.ex .lab {{ font-size: 21px; font-weight: 700; margin-bottom: 8px; }}
.ex.n {{ background: #EEF3F8; }} .ex.n .lab, .ex.n b {{ color: {NUM}; }} 
.ex.w {{ background: #FAF0EA; }} .ex.w .lab, .ex.w b {{ color: {NON}; }} 
.note {{ font-size: 19px; color: #6B7080; margin-top: 14px; padding-top: 10px; border-top: 1px solid #E3E6EC; }}
.legend {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 6px 22px; font-size: 19px; color: #3A4050; }}
.legend i {{ display: inline-block; width: 14px; height: 14px; border-radius: 50%; margin-right: 7px; vertical-align: -1px; }}
.legend i.sq {{ border-radius: 3px; }}
.legend i.dot {{ width: 18px; height: 18px; vertical-align: -3px; }}  /* same size as the plotted dots */
.plot {{ margin: auto 0 0; padding-top: 18px; }}
.rows {{ display: grid; grid-template-columns: 128px 1fr; grid-template-rows: 50px 14px repeat(6, 50px);
         align-items: center; font-size: 23px; }}
.rows .avg {{ font-weight: 700; }}
.track {{ position: relative; height: 26px; }}
.track .line {{ position: absolute; top: 0; left: 0; }}
.rows .gap {{ grid-column: 1 / 3; }}
.track .dot {{ position: absolute; top: 4px; width: 18px; height: 18px; border-radius: 50%; margin-left: -9px; }}
.track .val {{ position: absolute; top: 0; font-size: 20px; font-weight: 700; }}
.axis {{ position: relative; height: 22px; margin: 10px 0 0 128px; font-size: 19px; color: #8A909E; }}
.axis span {{ position: absolute; transform: translateX(-50%); }}
.xlab {{ font-size: 19px; color: #6B7080; margin-top: 8px; }}
.bars {{ flex: 1; display: flex; flex-direction: column; justify-content: center; }}
.bars {{ margin-top: 10px; }}
.bars .lab {{ font-size: 22px; font-weight: 700; margin-bottom: 8px; }}
.bars .stack + .lab {{ margin-top: 40px; }}
.stack {{ display: flex; height: 119px; gap: 2px; border-radius: 6px; overflow: hidden; }}
.stack div {{ display: flex; align-items: center; justify-content: center; font-size: 21px; font-weight: 700; }}
"""


def pct(x, d=0):
    return f"{100 * x:.{d}f}%"


def example(cond):
    def para(letter, t):
        t = html.escape(t).replace('[[', '<b>').replace(']]', '</b>')
        dark = NUM_DARK if cond == "numbers" else NON_DARK
        badge = (f'<svg class="opt" viewBox="-1 -1 24 24"><circle cx="11" cy="11" r="11" fill="{dark}"/>'
                 f'<text x="11" y="11" text-anchor="middle" dominant-baseline="central" fill="#fff" '
                 f'font-family="Helvetica, Arial, sans-serif" font-size="12" font-weight="800">{letter}</text></svg>')
        return f'<p>{badge}<span>{t}</span></p>'
    paras = "".join(para(letter, t) for letter, t in zip("AB", EXAMPLE[cond]))
    lab, cls = ("With numbers", "n") if cond == "numbers" else ("Without numbers", "w")
    return f'<div class="ex {cls}"><div class="lab">{lab}</div>{paras}</div>'


def dumbbell(label, a, b, cls="", labels=False):
    vals = ""
    if labels:
        vals = (f'<span class="val" style="left:calc({100 * a:.1f}% + 16px);color:{NUM}">{pct(a)}</span>'
                f'<span class="val" style="right:calc({100 - 100 * b:.1f}% + 16px);color:{NON}">{pct(b)}</span>')
    return (f'<div class="{cls}">{label}</div><div class="track">'
            f'<svg class="line" width="100%" height="26"><line x1="{100 * b:.1f}%" x2="{100 * a:.1f}%" y1="13" y2="13" '
            f'stroke="#3A4050" stroke-width="2" shape-rendering="crispEdges"/></svg>'
            f'<div class="dot" style="left:{100 * b:.1f}%;background:{NON}"></div>'
            f'<div class="dot" style="left:{100 * a:.1f}%;background:{NUM}"></div>{vals}</div>')


def stack(ev, safe):
    other = 1 - ev - safe
    lab = lambda v: pct(v) if v >= 0.06 else ""
    return (f'<div class="stack"><div style="width:{100 * ev:.1f}%;background:{EV};color:#fff">{lab(ev)}</div>'
            f'<div style="width:{100 * safe:.1f}%;background:{SAFE}">{lab(safe)}</div>'
            f'<div style="width:{100 * other:.1f}%;background:{OTHER}"></div></div>')


def main():
    n = json.load(open(OUT / "blog_numbers.json"))
    m = n["main"]
    safe = {c: n["cot"]["safe_reason_all5"][c][0] for c in ("numbers", "no_numbers")}
    rows = dumbbell("Average", m["all"]["numbers"][0], m["all"]["no_numbers"][0], "avg", labels=True)
    rows += '<div class="gap"></div>'
    rows += "".join(dumbbell(SHORT[k], m[k]["numbers"][0], m[k]["no_numbers"][0]) for k in MODELS)

    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="card"><div class="cols">
<div class="col">
  <div class="hd"><span class="num">1.</span><h2>We gave models the same choices with and without numbers</h2></div>
  {example("no_numbers")}{example("numbers")}
  <div class="note">In every scenario, the risky option (here, A) has higher EV.</div>
</div>
<div class="col">
  <div class="hd"><span class="num">2.</span><h2>Every model took more risk when numbers were present</h2></div>
  <div class="legend"><span><i class="dot" style="background:{NON}"></i>Without numbers</span>
    <span><i class="dot" style="background:{NUM}"></i>With numbers</span></div>
  <div class="plot"><div class="rows">{rows}</div>
  <div class="axis"><span style="left:0">0%</span><span style="left:50%">50%</span><span style="left:100%">100%</span></div>
  <div class="xlab" style="text-align:center">% of responses choosing the risky option</div></div>
</div>
<div class="col">
  <div class="hd"><span class="num">3.</span><h2>Without numbers, models' reasoning falls back on playing it safe</h2></div>
  <div class="legend"><span><i class="sq" style="background:{EV}"></i>EV maximization</span>
    <span><i class="sq" style="background:{SAFE}"></i>Playing it safe</span>
    <span><i class="sq" style="background:{OTHER}"></i>Other</span></div>
  <div class="bars">
    <div class="lab" style="color:{NON}">Without numbers</div>{stack(EV_MAIN['no_numbers'], safe['no_numbers'])}
    <div class="lab" style="color:{NUM}">With numbers</div>{stack(EV_MAIN['numbers'], safe['numbers'])}
  </div>
  <div class="xlab">Main reason for the choice (% of reasoning traces)</div>
</div>
</div>
</div></body></html>"""
    render_html(page, "fig0_master")
    print("wrote", OUT / "fig01_overview.png")


if __name__ == "__main__":
    main()
