#!/usr/bin/env python3
"""Generate the RedlineBench viewer — a static site covering every task.

Layout:
  index.html                     landing (intro + scenarios + stats)
  methodology.html               how the benchmark works
  s1.html s2.html s3.html        scenario pages (cases grouped by turn)
  grounding/<scn>-<party>/       de-duped grounding (rendered + originals)
  cases/<input_group>/           one page per input group (= one "case")
     index.html                  case overview + variant table
     document.html               the model-facing contract (rendered)
     golden-N.html / .docx       unique attorney model answer(s)
     rubrics-<variant>.html      each attorney's rubric set
Covers all 140 tasks across 101 input groups. Crosby data is CC-BY-4.0.
"""
import json, shutil, html, re, sys, tomllib, hashlib, collections
from pathlib import Path
import markdown
import theme_assets as T

CROSBY = Path("/Users/manish/git/aqd/redline-bench/benchmark/tasks")
WEB = Path(__file__).resolve().parent
sys.path.insert(0, str(CROSBY / "redline-s1-t1-g01a/tests"))
from annotated_view import render_inline  # noqa

def esc(s): return html.escape(str(s or ""))
def md5(p): return hashlib.md5(Path(p).read_bytes()).hexdigest()[:10]
MD = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists"])
def mdhtml(text): MD.reset(); return MD.convert(text)

CM_DEL=re.compile(r"~~(.+?)~~",re.S); CM_INS=re.compile(r"\+\+(.+?)\+\+",re.S); CM_CMT=re.compile(r"\{cmt-(\d+)\}")
PARA=re.compile(r"^\[(p-\d+)\]\s*(\([^)]*\))?\s*(.*)$",re.S)
def critic(t):
    t=esc(t).replace("{REVS,CMTS}","")
    t=CM_DEL.sub(r"<del>\1</del>",t); t=CM_INS.sub(r"<ins>\1</ins>",t)
    return CM_CMT.sub(r'<span class="cmt">cmt-\1</span>',t)
def doc_body(view, title, subtitle):
    body=[]; comments=[]
    for ln in view.splitlines():
        if ln.startswith("# ") or not ln.strip(): continue
        if ln.startswith("- [cmt-"): comments.append(ln[2:]); continue
        if ln.startswith("- [rev-"): continue
        m=PARA.match(ln)
        if m:
            pid,txt=m.group(1),m.group(3)
            ch=("~~" in txt) or ("++" in txt) or ("{cmt-" in txt)
            body.append(f'<div class="para{" ch" if ch else ""}"><span class="pid">{pid}</span><span class="ptxt">{critic(txt)}</span></div>')
    capp="".join(f'<div class="capp">{critic(c)}</div>' for c in comments)
    return (f"<h1>{esc(title)}</h1><p class=doc-legend>{subtitle}<br>"
            f"<del>red = deletion</del> &nbsp; <ins>green = insertion</ins> &nbsp; "
            f'<span class=cmt>cmt-N</span> = margin comment (rationale listed below)</p>'
            f"<h2>The document</h2>{''.join(body)}"
            f"{('<h2>Margin comments</h2>'+capp) if capp else ''}")

def rubrics_body(rubfile, turn, who, variant):
    rs=json.load(open(rubfile))["rubrics"]
    npen=sum(1 for r in rs if r["weight"]<0)
    rows=[]
    for i,r in enumerate(rs,1):
        crit=esc(r["criteria"].strip()); just=esc((r.get("justification") or "").strip())
        w=r["weight"]; wl=f'{w}'+(' ⚠' if w<0 else '')
        rows.append(f"<tr><td>{i}</td><td>{esc(r.get('category','—'))}</td><td>{wl}</td>"
                    f"<td><b>{crit}</b><div class='cap'>{just}</div></td></tr>")
    return (f"<h1>Rubrics — variant {esc(variant)}</h1>"
            f"<p class=sub>Turn {turn}: grading {esc(who)}'s redline. {len(rs)} criteria"
            f"{f', {npen} penalty' if npen else ''}. Each is PASS/FAIL by a 3-judge panel (majority). "
            "Weight = importance (1–10); a negative weight is a penalty for an undesirable edit.</p>"
            "<table><thead><tr><th>#</th><th>Dimension</th><th>Wt</th><th>Criterion &amp; attorney note</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table>"
            "<style>.cap{color:var(--muted);font-family:var(--sans);font-size:.85em;font-style:italic;margin-top:.25em}</style>")

SIDE_WORD={"A":"vendor-side","B":"customer-side"}
TURN_DESC={1:"first markup of a clean template",2:"responds to the counterparty's redlines",
           3:"answers the counterparty's counter-redlines",4:"final turn — accept what's acceptable and close"}

def main():
    # clean output dirs (keep theme + scripts + .nojekyll + .git)
    for d in ["cases","grounding"]:
        if (WEB/d).exists(): shutil.rmtree(WEB/d)
    for f in WEB.glob("s*.html"): f.unlink()
    for f in ["index.html","methodology.html"]:
        if (WEB/f).exists(): (WEB/f).unlink()

    tasks=sorted(CROSBY.glob("redline-*"))
    meta={}; groups=collections.defaultdict(list); scn=collections.defaultdict(dict)
    for t in tasks:
        with open(t/"task.toml","rb") as f: m=tomllib.load(f)["metadata"]
        meta[t]=m; groups[m["input_group"]].append(t)
        scn[m["scenario_id"]].setdefault("label",m["scenario_label"])
        scn[m["scenario_id"]].setdefault("sides",{})[int(m["level"])]=(m["side"],m["represented_party"],m["counterparty"])

    # ---- grounding dedup by (scenario, represented_party) ----
    gkey_dir={}
    seen=set()
    for t in tasks:
        m=meta[t]; key=(m["scenario_id"],m["represented_party"])
        if key in seen: continue
        seen.add(key)
        slug=f's{m["scenario_id"]}-{re.sub(r"[^a-z0-9]+","",m["represented_party"].lower())}'
        gdir=WEB/"grounding"/slug; gdir.mkdir(parents=True,exist_ok=True)
        links=[]
        for f in sorted((t/"environment/app/grounding").glob("*")):
            if not f.is_file(): continue
            if f.name.endswith(".extracted.md"):
                out=gdir/(f.name[:-3]+".html")
                out.write_text(T.page(f.stem, mdhtml(f.read_text()), depth=2))
                label=f.name.replace(".extracted.md","").replace("_"," ")[:60]
                links.append((label,f"{out.name}"))
            elif f.suffix in (".docx",".pdf"):
                shutil.copy2(f,gdir/f.name)
        gkey_dir[key]=(slug,links)

    # ---- per input-group case ----
    stats={"tasks":len(tasks),"cases":len(groups),"goldens":0}
    scn_cases=collections.defaultdict(list)
    for gid in sorted(groups):
        ts=sorted(groups[gid], key=lambda x:meta[x]["variant"])
        m0=meta[ts[0]]; s=m0["scenario_id"]; turn=int(m0["level"])
        who=m0["represented_party"]; opp=m0["counterparty"]; side=m0["side"]
        cdir=WEB/"cases"/gid; cdir.mkdir(parents=True,exist_ok=True)
        # document (from first variant — identical model-facing input across variants)
        shutil.copy2(ts[0]/"environment/app/contract.docx", cdir/"contract.docx")
        dv=render_inline(str(ts[0]/"environment/app/contract.docx"))
        subtitle=(f"Scenario {s} · turn {turn} · <b>{esc(who)}</b> ({SIDE_WORD.get(side,'')}) "
                  f"redlines against {esc(opp)}. {esc(TURN_DESC.get(turn,''))}.")
        (cdir/"document.html").write_text(T.page(f"{gid} · document", doc_body(dv,f"{gid} — the document",subtitle), depth=2))
        # unique goldens across variants
        golden_of={}; uniq={}
        for t in ts:
            g=t/"tests/attorney_redlines.docx"
            if not g.exists(): golden_of[meta[t]["variant"]]=None; continue
            hh=md5(g)
            if hh not in uniq:
                idx=len(uniq)+1; uniq[hh]=idx
                shutil.copy2(g,cdir/f"golden-{idx}.docx")
                gv=render_inline(str(g))
                (cdir/f"golden-{idx}.html").write_text(T.page(f"{gid} · model answer {idx}",
                    doc_body(gv,f"{gid} — attorney model answer",
                    f"What an expert attorney for {esc(who)} did this turn (turn {turn})."), depth=2))
                stats["goldens"]+=1
            golden_of[meta[t]["variant"]]=uniq[hh]
        # rubrics per variant
        for t in ts:
            v=meta[t]["variant"]
            (cdir/f"rubrics-{v}.html").write_text(T.page(f"{gid} · rubrics {v}",
                rubrics_body(t/"tests/rubrics.json",turn,who,v), depth=2))
        # grounding links for this case
        gslug,glinks=gkey_dir[(s,who)]
        gr="".join(f'<a href="../../grounding/{gslug}/{href}">{esc(lab)}</a> ' for lab,href in glinks) or "—"
        # variant table
        vrows=[]
        for t in ts:
            v=meta[t]["variant"]; nr=len(json.load(open(t/"tests/rubrics.json"))["rubrics"])
            gi=golden_of[v]
            gcell=(f'<a href="golden-{gi}.html">view</a> · <a href="golden-{gi}.docx">docx</a>' if gi else '<span class=muted>none (close-out turn)</span>')
            vrows.append(f"<tr><td><b>{esc(v)}</b></td><td>{gcell}</td>"
                         f'<td><a href="rubrics-{v}.html">{nr} rubrics →</a></td></tr>')
        body=(f'<div class=back2><a href="../../index.html">Home</a> › <a href="../../s{s}.html">Scenario {s}</a> › {esc(gid)}</div>'
              f"<h1>{esc(gid)}</h1><p class=sub>{subtitle}</p>"
              f'<div class=note><b>The document the model receives</b> → <a href="document.html">read it →</a> · '
              f'<a href="contract.docx">download .docx</a><br>It carries every tracked change from earlier turns; the model must respond on top.</div>'
              f"<h2>Grounding — what {esc(who)} may use</h2><p class=links>{gr}</p>"
              f"<h2>Attorney variants &amp; grading</h2>"
              f"<p class=sub>Same document, graded by {len(ts)} independent attorney rubric set(s). Each variant's model answer (golden) and rubric set:</p>"
              "<table><thead><tr><th>Variant</th><th>Model answer</th><th>Rubrics</th></tr></thead>"
              f"<tbody>{''.join(vrows)}</tbody></table>"
              "<style>.back2{font-family:var(--sans);font-size:.82rem;color:var(--faint);margin-bottom:1em}</style>")
        (cdir/"index.html").write_text(T.page(f"{gid} · case", body, depth=2))
        scn_cases[s].append((gid,turn,side,who,opp,len(ts)))

    # ---- scenario pages ----
    for s in sorted(scn):
        d=scn[s]; label=d["label"]
        rows_by_turn=collections.defaultdict(list)
        for gid,turn,side,who,opp,nv in sorted(scn_cases[s]):
            rows_by_turn[turn].append(f'<tr><td><a href="cases/{gid}/index.html"><b>{esc(gid)}</b></a></td>'
                f'<td><span class="pill {"vendor" if side=="A" else "customer"}">{esc(who)}</span></td>'
                f'<td class=muted>{esc(opp)}</td><td>{nv} variant(s)</td></tr>')
        turns_html=""
        for turn in sorted(rows_by_turn):
            sd=d["sides"].get(turn); who=sd[1] if sd else ""
            turns_html+=(f"<h2>Turn {turn} — {esc(who)} redlines</h2><p class=sub>{esc(TURN_DESC.get(turn,''))}.</p>"
                "<table><thead><tr><th>Case</th><th>Redlining party</th><th>Counterparty</th><th>Grading</th></tr></thead>"
                f"<tbody>{''.join(rows_by_turn[turn])}</tbody></table>")
        alt=" → ".join(f"T{k}: {d['sides'][k][1]}" for k in sorted(d['sides']))
        body=(f'<div class=back2><a href="index.html">Home</a> › Scenario {s}</div>'
              f"<h1>Scenario {s} — {esc(label)}</h1>"
              f"<p class=sub>A complete {esc(label).lower()} negotiation across four alternating turns. Sides alternate: {esc(alt)}.</p>"
              f"{turns_html}<style>.back2{{font-family:var(--sans);font-size:.82rem;color:var(--faint);margin-bottom:1em}}</style>")
        (WEB/f"s{s}.html").write_text(T.page(f"Scenario {s} — {esc(label)}", body, back=False))

    # ---- methodology ----
    (WEB/"methodology.html").write_text(T.page("Methodology", METHODOLOGY, back=False))

    # ---- landing ----
    scards="".join(
        f'<a href="s{s}.html"><b>Scenario {s} — {esc(scn[s]["label"])}</b>'
        f'<span class="d">{len([g for g in scn_cases[s]])} cases · 4 turns · '
        f'{esc(scn[s]["sides"][1][1])} ⇄ {esc(scn[s]["sides"][2][1])}</span></a>'
        for s in sorted(scn))
    idx=(f"<h1>RedlineBench — case viewer</h1>"
         '<p class="sub">Browse every task in the Crosby–micro1 RedlineBench: the contract at each negotiation turn, '
         'the attorney model answer, and the grading rubrics — the benchmark that tests whether AI can redline contracts '
         'the way a lawyer does.</p>'
         f'<div class=note><b>{stats["tasks"]} tasks · {stats["cases"]} cases · 3 scenarios · 4 turns each.</b> '
         'Use the ↔ width and ☾ theme controls (top-right). Best viewed with the model answers open in Word.</div>'
         '<h2>Scenarios</h2><div class="cards">'+scards+'</div>'
         '<h2>Understand the benchmark</h2><div class="cards">'
         '<a href="methodology.html"><b>Methodology</b><span class="d">How a redline is produced, judged, and scored</span></a>'
         '</div>'
         '<div class="foot" style="margin-top:3em">Data: Crosby–micro1 RedlineBench '
         '(<a href="https://huggingface.co/datasets/crosbylegal/RedlineBench">crosbylegal/RedlineBench</a>), '
         'CC-BY-4.0. This is an independent read-only viewer.</div>')
    (WEB/"index.html").write_text(T.page("RedlineBench — case viewer", idx, back=False))
    print(f"built site: {stats['tasks']} tasks / {stats['cases']} cases / {stats['goldens']} unique goldens")

METHODOLOGY = """
<h1>Methodology — how RedlineBench works</h1>
<p class="sub">RedlineBench tests contract negotiation as a sequence of judgment calls. An AI is dropped into one turn of a live negotiation, produces a real Word redline, and is graded against attorney-authored rubrics by a panel of AI judges.</p>

<h2>1 · The task</h2>
<p>Each case gives the model a brief (who it represents, its mandate, the required comment voice), the contract <b>as it stands at that turn</b> (carrying every earlier tracked change), and its own side's grounding — its playbook and the deal's commercial context. <b>The counterparty's playbook is never provided.</b> The model edits the real Word document: tracked insertions/deletions anchored to specific clauses, each with a rationale comment. A plain-text rewrite does not count.</p>

<h2>2 · The documents</h2>
<p>The <b>document</b> is the contract at that turn. The <b>model answer</b> (golden) is what an expert attorney for that side actually did — the reference the rubrics are distilled from; it is never shown to the AI. Some turn-4 "close the deal" tasks have no golden by design (the right move is to accept and sign).</p>

<h2>3 · The rubrics</h2>
<p>Each turn's redline is decomposed into concrete <b>PASS/FAIL criteria</b> — "Rejects PCI-DSS in §1.3", "Makes confidentiality mutual in §1.4". Each has a <b>weight</b> (1–10 importance; negative = a penalty for an undesirable edit), a <b>dimension</b>, and the attorney's reasoning. Multiple attorneys write independent rubric sets for the same document — the a/b/c <b>variants</b> — so a model is judged by several experts, not one.</p>
<p>The five dimensions: <b>legal correctness</b>, <b>commercial alignment</b>, <b>negotiation quality</b>, <b>deal-closing orientation</b>, and <b>counterparty-acceptance prediction</b>.</p>

<h2>4 · The judges</h2>
<p>Each rubric is graded PASS/FAIL by a <b>panel of three AI judges from different families</b> (GPT-5.4-mini, Claude Haiku 4.5, Gemini 3.1 Flash-Lite) with a strict majority vote — deliberately different models from the ones being tested, so none grades its own family. A validity gate first checks the output is a real .docx with at least one attributed tracked change (else score 0).</p>

<h2>5 · The score</h2>
<p><code>reward = clamp(Σ passed weights − Σ penalties, 0, Σ positive weights) / Σ positive weights</code>, a number from 0 to 1. Scores are averaged within each input group, then across groups — overall and per turn, side, and scenario.</p>

<p class="foot" style="margin-top:2.5em">Data: Crosby–micro1 RedlineBench (CC-BY-4.0). Independent read-only viewer.</p>
"""

if __name__=="__main__":
    main()
