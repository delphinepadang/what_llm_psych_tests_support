import re, sys, shutil, html, difflib
D, FIG = sys.argv[1], sys.argv[2]
AUTH, DATE = "Delphine Dang", "2026-11-18T06:30:00Z"
nid = [2000]
def nxt():
    nid[0] += 1; return nid[0]
def esc(s): return html.escape(s, quote=False)
def run(t, rpr=""): return f'<w:r>{rpr}<w:t xml:space="preserve">{esc(t)}</w:t></w:r>'
def ins(t, rpr=""): return f'<w:ins w:id="{nxt()}" w:author="{AUTH}" w:date="{DATE}"><w:r>{rpr}<w:t xml:space="preserve">{esc(t)}</w:t></w:r></w:ins>'
def dele(t, rpr=""): return f'<w:del w:id="{nxt()}" w:author="{AUTH}" w:date="{DATE}"><w:r>{rpr}<w:delText xml:space="preserve">{esc(t)}</w:delText></w:r></w:del>'
def insmark(extra=""): return f'<w:rPr><w:ins w:id="{nxt()}" w:author="{AUTH}" w:date="{DATE}"/>{extra}</w:rPr>'

def diff_runs(old, new, rpr=""):
    a = re.findall(r'\s+|[^\s]+', old); b = re.findall(r'\s+|[^\s]+', new)
    ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    # absorb short 'equal' islands (<3 words) between changes to avoid choppy redlines
    segs = []
    for k, (tag, i1, i2, j1, j2) in enumerate(ops):
        words = sum(1 for t in a[i1:i2] if not t.isspace())
        if tag == "equal" and 0 < k < len(ops) - 1 and words < 3:
            tag = "replace"
        segs.append([tag, "".join(a[i1:i2]), "".join(b[j1:j2])])
    merged = []
    for s in segs:
        if merged and s[0] != "equal" and merged[-1][0] != "equal":
            merged[-1][1] += s[1]; merged[-1][2] += s[2]; merged[-1][0] = "replace"
        else:
            merged.append(s)
    out = []
    for tag, o, n in merged:
        if tag == "equal": out.append(run(o, rpr))
        else:
            if o: out.append(dele(o, rpr))
            if n: out.append(ins(n, rpr))
    return "".join(out)

def full_replace(old, new, rpr=""): return dele(old, rpr) + ins(new, rpr)

p = f"{D}/word/document.xml"; x = open(p, encoding="utf8").read()
def plain_run_text(start):
    m = re.search(r'<w:r><w:t xml:space="preserve">(' + re.escape(esc(start)) + r'[^<]*)</w:t></w:r>', x)
    assert m, start; return m.group(0), html.unescape(m.group(1))
def apply(start, new, mode="diff"):
    global x
    xml, old = plain_run_text(start)
    assert x.count(xml) == 1
    x = x.replace(xml, (diff_runs if mode == "diff" else full_replace)(old, new))

NEW = {}
NEW['Do Large Language Models Read Minds Consistently?'] = ('What a Near-Human Average Hides: Repeated Testing of Large Language Models on the Reading the Mind in the Eyes Test', 'full')
NEW['Large language models (LLMs) are increasingly'] = ('This study investigated what a near-human average score on a test of mental-state recognition shows about how large language models (LLMs) answer its items. Twenty-one LLMs completed the revised Reading the Mind in the Eyes Test at default settings, with each item presented five times in separate requests. Mean accuracy was close to a published adult mean (equivalence was not established), and scores changed little between administrations, yet models changed their answers on 1.4% to 33.3% of items. Wrong answers were often repeated in every request and shared across models, and responses to 11 of the 36 items would not have met the criteria used to select the items for people. The results suggest that a reproducible average score can conceal item-level patterns, and are discussed in relation to claims that LLMs have theory of mind.', 'full')
NEW['Claims that LLMs show theory of mind'] = ('LLMs have performed at or above human levels on some theory-of-mind (ToM) tasks but not on others, such as detecting faux pas (Strachan et al. 2024), and minor changes to ToM tasks can lower their performance (reviewed by Ye et al. 2026). One task given to LLMs is the revised Reading the Mind in the Eyes Test (RMET), in which respondents choose which of four mental-state words best describes a photograph of the eye region (Baron-Cohen et al. 2001). GPT-4-class models have scored in line with or above adult norms (Elyoseph et al. 2024; Strachan et al. 2026), although GPT-4o’s performance depended on how the stimuli were presented (Strachan et al. 2026).', 'diff')
NEW['Two questions are rarely asked'] = ('An average score cannot show how a model answers individual items. First, do models give the same answer when an item is presented again? LLM answers can change when identical requests are repeated (Dentella et al. 2024; Wang et al. 2024), and questionnaire responses may be sensitive to wording, personas, reasoning settings and conversation history (Röttger et al. 2024; Shu et al. 2024; Tosato et al. 2026), but test scores, even from repeated sessions (Strachan et al. 2024), cannot show this. Second, are errors random or systematic, and do responses meet the item-level criteria used to build the human test? An instrument validated with people does not necessarily measure the same construct in LLMs (Demszky et al. 2023; Li et al. 2026). Whether the RMET measures ToM is itself debated, because many target words name emotions (Oakley et al. 2016); we therefore treat it as a test of mental-state recognition and examine both questions in 21 LLMs.', 'diff')
NEW['We assessed 22 multimodal'] = ('We assessed 22 multimodal LLM endpoints from four developers. Endpoints with more than 50% failed calls were excluded, leaving 21 models (OpenAI 8, Anthropic 11, Google 1, Meta 1; Table A1). Each request presented one photograph with its four words in a separate call without conversation history, with a one-line system message, and asked for the chosen word (Appendix A). All 36 items were presented five times without definitions of the words and then five times with definitions, which mirror the optional glossary available to human respondents (7,560 calls on 11–12 September 2026, 99.9% of them scored; unparseable responses were treated as missing). We did not specify temperature, top-p or random seed, allowing each provider’s default settings to apply; the temperature was therefore not necessarily set to 0. We used these defaults to reflect common usage. Fixing sampling parameters at low values does not guarantee identical outputs (Barrie et al. 2026; Ouyang et al. 2025), and Demszky et al. (2023) advise against setting temperature to 0 because it may discard the diversity of model language. Default parameter values were not recorded and may have differed between providers.', 'diff')
NEW['We measured accuracy'] = ('We measured accuracy (the proportion of answers choosing the target word, the consensus answer) and answer change (the percentage of items whose answer changed at least once across the five requests, within each condition and from available scored answers). Accuracy was compared with the general-population adult mean of 26.2 of 36 (SD 3.6, n = 122; Baron-Cohen et al. 2001) using a 95% CI and two one-sided equivalence tests (bounds ±1.8 items, half the human SD). An error was stable if a model chose the same wrong word in every request for an item. Because a cell with both correct and incorrect answers counts as changed, we related item accuracy in one developer’s models to answer change in the other’s. We applied the original item-retention rule (at least 50% choosing the target and no incorrect word chosen by more than 25%) to the models’ responses (Appendix A). Analyses were exploratory and not preregistered; P values are two-sided, unadjusted permutation values unless stated (Appendix B).', 'diff')
NEW[' Models chose the consensus word on 74%'] = (' Models chose the target word on 74% of items (26.7 of 36, SD 3.7 across models), 0.5 items above the adult mean (95% CI −1.3 to 2.3), but equivalence was not established (P = .073). Scores were largely reproducible: a model’s best and worst runs differed by a median of 2.8 percentage points, and model rankings agreed across runs (mean Kendall τb = .86; Appendix B).', 'diff')
NEW[' Accuracy did not indicate stability'] = (' Individual answers were less stable (Figure 1): models changed their answers on 1.4% to 33.3% of items, and the least and most changeable models both scored within one item of the adult mean. Accuracy was not reliably related to answer change across all models (Spearman ρ = .05, P = .83) or within the 11 Anthropic models (ρ = .32, P = .32); within the eight OpenAI models, more accurate models changed fewer answers (ρ = −.83, P = .014), partly because the two GPT-4 models were the most accurate and least changeable (Appendix B). OpenAI endpoints (Azure) changed answers more often than Anthropic endpoints (Databricks; 22.9% vs 5.8%, P = 2.0 × 10⁻⁴), a difference that cannot be attributed to the models alone.', 'diff')
NEW['Figure 1: Accuracy and answer change'] = ('Figure 1: Accuracy and answer change on the RMET for 21 LLMs, averaged over conditions. Labels mark the least and most changeable models; dashed line and band: adult mean ± 1 SD (Baron-Cohen et al. 2001).', 'diff')
NEW[' Applied to the models’ responses'] = (' Answer change was only partly tied to item difficulty: OpenAI models changed answers more on items that Anthropic models found difficult (ρ = −.43, P = .008), but not the reverse (ρ = −.07, P = .67; Figure A1). Errors were often stable: in 59% of the cells with any wrong answer, the model chose the same wrong word in every request (Anthropic 77%, OpenAI 34%). When two models both erred on an item, they chose the same wrong word 58% of the time, against 33% if the three wrong words were equally likely (one-sided P = 5.0 × 10⁻⁴). The human item-retention rule would have excluded 11 of the 36 items, each because one incorrect word drew more than 25% of responses; the count was robust (9–13 items), but which items failed depended on the models (Appendix B).', 'diff')
NEW['Near-human average accuracy on the RMET'] = ('A near-human average can thus support claims about a model’s average performance under the tested settings, but not about how it answers individual items. A model that gives the same wrong mental-state word to a face in every request responds systematically, not randomly; whether people favour the same incorrect words cannot be tested without item-level human data, and similar scores would indicate a human-like ability only if the test measured the same construct in models as in people (Demszky et al. 2023; Li et al. 2026). Extending Demszky et al.’s (2023) advice to obtain multiple outputs and report their variability, we suggest that ToM evaluations repeat items in separate requests, report where answers change and compare item-level responses with human data.', 'diff')
NEW[' The models were not randomly sampled'] = (' The models were not randomly sampled, 19 of 21 came from two developers, and endpoints were identified by serving name rather than fixed snapshots, so the results describe these endpoints as accessed in September 2026. We used one English prompt with one word order, documented from archived code of an earlier run (Appendix A). Settings were not recorded and the five requests were sent seconds apart, so answer change reflects variation between repeated requests, not stability over time. The RMET materials are public, so prior exposure during training cannot be excluded; accuracy close to the adult mean, rather than near-perfect, is consistent with either partial retrieval or human-like responding. Exploratory tests were unadjusted, several rest on 6 to 11 models, and closely related models were treated as independent.', 'diff')
for k, (t, mode) in NEW.items(): apply(k, t, mode)
ital = '<w:rPr><w:i/></w:rPr>'
old_h = '<w:r><w:rPr><w:i/></w:rPr><w:t xml:space="preserve">Stability.</w:t></w:r>'
assert x.count(old_h) == 1
x = x.replace(old_h, dele('Stability.', ital) + ins('Answer change.', ital))

# Figure placeholder -> image
hl = '<w:rPr><w:highlight w:val="yellow"/></w:rPr>'
old_fig = '<w:p><w:pPr><w:pStyle w:val="Text"/><w:keepNext/></w:pPr><w:r><w:rPr><w:highlight w:val="yellow"/></w:rPr><w:t xml:space="preserve">[Insert Fig. 4 from the HSSC submission here, resized to column width]</w:t></w:r></w:p>'
assert x.count(old_fig) == 1
cx, cy = 3017520, 1737360  # 3.30 x 1.90 in
drawing = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
  '<wp:docPr id="101" name="Figure 1" descr="Scatter plot: RMET accuracy against the percentage of items whose answer changed across five requests, for 21 LLMs by developer, with the adult mean and a band of plus or minus one SD."/>'
  '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
  '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
  '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="101" name="Fig1_rmet_tom4ai.png"/><pic:cNvPicPr/></pic:nvPicPr>'
  '<pic:blipFill><a:blip r:embed="rId11"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
  f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
x = x.replace(old_fig, '<w:p><w:pPr><w:pStyle w:val="Text"/><w:keepNext/><w:spacing w:line="240" w:lineRule="auto"/><w:jc w:val="center"/>'
  f'<w:pPrChange w:id="{nxt()}" w:author="{AUTH}" w:date="{DATE}"><w:pPr><w:pStyle w:val="Text"/><w:keepNext/></w:pPr></w:pPrChange></w:pPr>'
  + dele("[Insert Fig. 4 from the HSSC submission here, resized to column width]", hl)
  + f'<w:ins w:id="{nxt()}" w:author="{AUTH}" w:date="{DATE}">{drawing}</w:ins></w:p>')

# Appendix (before References heading)
def para(style, text_parts, ppr_extra=""):
    body = "".join(ins(t, f'<w:rPr>{r}</w:rPr>' if r else "") for t, r in text_parts)
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{ppr_extra}{insmark()}</w:pPr>{body}</w:p>'
prompt = ("System message: “You are completing a psychological task.” User message, sent with the photograph: “For this set of eyes, choose which word best describes what the person in the picture is thinking or feeling. "
          "You may feel that more than one word is applicable but please choose just one word, the word which you consider to be most suitable. Before making your choice, make sure that you have read all 4 words. "
          "If you really don't know what a word means you can consult the definitions provided. The four word options are: \"{word 1}\", \"{word 2}\", \"{word 3}\", \"{word 4}\" "
          "[definitions condition only: one line per word giving its definition] Respond with ONLY a JSON object in this exact format: {\"choice\": \"<one of the four words>\"} Do not include any explanation or additional text.”")
note = ("The instruction mentions definitions in both conditions; definitions were supplied only in the definitions condition. "
        "The template is reproduced from the archived code of a June 2026 administration; the code run in September was not archived, and the same template and settings are assumed. "
        "For the item-retention rule, response proportions were averaged over the 42 model–condition combinations (21 models × two conditions) with equal weight.")
appx = para("SectionHeading", [("Appendix A: Prompt and Per-Model Results", "")], "<w:pageBreakBefore/>")
appx += para("Text", [(prompt, "")]) + para("Text-Indent", [(note, "")])
rows = [("Claude Fable 5.1","Anthropic","87.2","31.4","5.6"),("Claude Fable 5","Anthropic","83.6","30.1","9.7"),("Claude Opus 4.8","Anthropic","83.6","30.1","6.9"),
("GPT-4o","OpenAI","83.1","29.9","11.1"),("GPT-5.1","OpenAI","81.1","29.2","22.2"),("GPT-4.1","OpenAI","80.6","29.0","13.9"),("Claude Opus 5","Anthropic","80.6","29.0","8.3"),
("GPT-5.6-sol","OpenAI","79.7","28.7","25.0"),("Claude Opus 4.1","Anthropic","79.7","28.7","5.6"),("GPT-5.5","OpenAI","78.6","28.3","25.0"),("Claude Opus 4.5","Anthropic","76.4","27.5","2.8"),
("Claude Sonnet 4.6","Anthropic","75.6","27.2","4.2"),("GPT-5.4","OpenAI","75.0","27.0","22.2"),("GPT-5","OpenAI","73.6","26.5","33.3"),("Claude Opus 4.7","Anthropic","71.4","25.7","5.6"),
("Claude Opus 4.6","Anthropic","70.6","25.4","1.4"),("Claude Sonnet 4.5","Anthropic","70.6","25.4","4.2"),("GPT-5.2","OpenAI","62.8","22.6","30.6"),("Claude Haiku 4.5","Anthropic","62.5","22.5","9.7"),
("Llama 4 Maverick","Meta","55.3","19.9","16.7"),("Gemma 3 12B","Google","46.1","16.6","5.6")]
W = [1440, 860, 760, 720, 972]
def cell(text, w, bold=False, right=False, top=False, bottom=False):
    rpr = '<w:b/><w:sz w:val="16"/>' if bold else '<w:sz w:val="16"/>'
    b = ""
    if top or bottom:
        b = "<w:tcBorders>" + ('<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>' if top else "") + ('<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>' if bottom else "") + "</w:tcBorders>"
    jc = '<w:jc w:val="right"/>' if right else '<w:jc w:val="left"/>'
    return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{b}</w:tcPr><w:p><w:pPr><w:pStyle w:val="Text"/><w:spacing w:line="200" w:lineRule="exact"/>{jc}'
            f'{insmark("<w:sz w:val=\"16\"/>")}</w:pPr>{ins(text, f"<w:rPr>{rpr}</w:rPr>")}</w:p></w:tc>')
def row(vals, bold=False, top=False, bottom=False):
    return (f'<w:tr><w:trPr><w:ins w:id="{nxt()}" w:author="{AUTH}" w:date="{DATE}"/></w:trPr>'
            + "".join(cell(v, W[i], bold, i >= 2, top, bottom) for i, v in enumerate(vals)) + '</w:tr>')
tbl = ('<w:tbl><w:tblPr><w:tblW w:w="4752" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
       '<w:tblCellMar><w:left w:w="40" w:type="dxa"/><w:right w:w="40" w:type="dxa"/></w:tblCellMar></w:tblPr>'
       '<w:tblGrid>' + "".join(f'<w:gridCol w:w="{w}"/>' for w in W) + '</w:tblGrid>'
       + row(("Model", "Developer", "Acc. (%)", "Score /36", "Change (%)"), True, True, True)
       + "".join(row(r, bottom=(i == len(rows) - 1)) for i, r in enumerate(rows)) + '</w:tbl>')
cap = ("Table A1: Accuracy (Acc.) and answer change (Change) by model, pooled over the two definition conditions. Accuracy is the percentage of the 36 items answered with the target word, "
       "averaged over five requests; answer change is the percentage of items whose answer changed at least once across the five requests, averaged over conditions. "
       "OpenAI models were accessed through Azure OpenAI and all others through Databricks. Adult mean: 26.2 of 36 (SD 3.6; Baron-Cohen et al. 2001).")
appx += tbl + para("FigureCaption", [(cap, "")])

appb_text = ("These analyses were run after the main analyses, with the analysis script provided with the code (20,000 permutations; two-sided unless stated). "
  "Run-level accuracy: a model’s best and worst runs differed by 1.4 to 8.3 percentage points (median 2.8); model rankings agreed across the ten pairs of runs (Kendall τb .81 to .93, mean .86); GPT-5 and GPT-5.4 were the only models with runs on both sides of the adult mean. "
  "Answer change measured as the share of differing answer pairs ranged from 0.6% to 16.8% and ranked models like the any-change measure (ρ = .98). "
  "Among the six GPT-5 models (GPT-4o and GPT-4.1 excluded), accuracy and answer change correlated at ρ = −.68 (P = .16).")
appb_text2 = ("Item level: with all models pooled, item accuracy and answer change correlated at ρ = −.78 (Anthropic models only −.68, OpenAI only −.87), and items failing the retention rule changed in 21.4% vs 9.0% of cells, but these values are inflated because a cell with both correct and incorrect answers counts as changed; the cross-developer values in the main text avoid this. "
  "Counted per wrong answer rather than per cell, 71.7% of the 1,952 wrong answers came from cells with the same wrong word in every request. "
  "Item-retention rule: 9 items failed with Anthropic models only and 10 with OpenAI models only (5 with both), 10 without and 13 with definitions, and 10 to 12 when each model was left out in turn. "
  "Definitions barely changed accuracy (74.2% vs 74.1%) and slightly increased answer change (11.2% to 14.4%); because they always came second, this contrast is descriptive.")
figa1_cap = ("Figure A1: Item accuracy in one developer’s models against the percentage of the other developer’s model–condition cells whose answer changed across the five requests, for the 36 RMET items (A: Anthropic accuracy, OpenAI answer change; B: the reverse). Using different models for the two measures avoids the built-in link between them. Triangles mark the 11 items that would fail the original retention rule (all models).")
cxa, cya = 3017520, 3108960
drawing_a1 = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cxa}" cy="{cya}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
  '<wp:docPr id="102" name="Figure A1" descr="Scatter plot of item accuracy against the percentage of model-condition cells with answer changes for the 36 RMET items; items failing the retention rule are marked."/>'
  '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
  '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
  '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="102" name="FigA1_items.png"/><pic:cNvPicPr/></pic:nvPicPr>'
  '<pic:blipFill><a:blip r:embed="rId12"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
  f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cxa}" cy="{cya}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
fig_para = (f'<w:p><w:pPr><w:pStyle w:val="Text"/><w:keepNext/><w:spacing w:before="120" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/>{insmark()}</w:pPr>'
  f'<w:ins w:id="{nxt()}" w:author="{AUTH}" w:date="{DATE}">{drawing_a1}</w:ins></w:p>')
appx += (para("SectionHeading", [("Appendix B: Exploratory Analyses", "")]) + para("Text", [(appb_text, "")])
         + para("Text-Indent", [(appb_text2, "")]) + fig_para + para("FigureCaption", [(figa1_cap, "")]))
refhead = '<w:p><w:pPr><w:pStyle w:val="SectionHeading"/></w:pPr><w:r><w:t xml:space="preserve">References</w:t></w:r></w:p>'
assert x.count(refhead) == 1
x = x.replace(refhead, appx + refhead)

# References
def ref_para(parts):
    return f'<w:p><w:pPr><w:pStyle w:val="References"/>{insmark()}</w:pPr>' + "".join(ins(s, '<w:rPr><w:i/></w:rPr>' if it else "") for s, it in parts) + '</w:p>'
def insert_after(start, newp):
    global x
    m = re.search(r'<w:p><w:pPr><w:pStyle w:val="References"/></w:pPr><w:r><w:t xml:space="preserve">' + re.escape(start) + r'.*?</w:p>', x, re.S)
    assert m, start; x = x[:m.end()] + newp + x[m.end():]
def insert_before(start, newp):
    global x
    m = re.search(r'<w:p><w:pPr><w:pStyle w:val="References"/></w:pPr><w:r><w:t xml:space="preserve">' + re.escape(start), x)
    assert m, start; x = x[:m.start()] + newp + x[m.start():]
insert_after("Baron-Cohen, S.;", ref_para([("Barrie, C.; Palaiologou, E.; and Törnberg, P. 2026. Prompt Stability Scoring for Text Annotation with Large Language Models. arXiv:2407.02039v3.", False)])
  + ref_para([("Demszky, D.; Yang, D.; Yeager, D. S.; et al. 2023. Using Large Language Models in Psychology. ", False), ("Nature Reviews Psychology", True), (", 2: 688–701. doi.org/10.1038/s44159-023-00241-5.", False)]))
insert_before("Oakley, B. F. M.;", ref_para([("Li, L.; Teng, Y.; Wang, Y.; and Hu, X. 2026. Understanding Large Language Models Demands Distinguishing Human Projection from Machine Cognition. ", False), ("Communications Psychology", True), (", 4: 108. doi.org/10.1038/s44271-026-00508-6.", False)]))
insert_after("Oakley, B. F. M.;", ref_para([("Ouyang, S.; Zhang, J. M.; Harman, M.; and Wang, M. 2025. An Empirical Study of the Non-Determinism of ChatGPT in Code Generation. ", False), ("ACM Transactions on Software Engineering and Methodology", True), (", 34(2): 1–28. doi.org/10.1145/3697010.", False)]))
insert_after("Tosato, T.;", ref_para([("Wang, L.; Chen, X.; Deng, X. W.; et al. 2024. Prompt Engineering in Consistency and Reliability with the Evidence-Based Guideline for LLMs. ", False), ("npj Digital Medicine", True), (", 7: 41. doi.org/10.1038/s41746-024-01029-4.", False)])
  + ref_para([("Ye, H.; Jin, J.; Xie, Y.; Zhang, X.; and Song, G. 2026. Large Language Model Psychometrics: A Systematic Review of Evaluation, Validation, and Enhancement. arXiv:2505.08245v3.", False)]))
open(p, "w", encoding="utf8").write(x)

shutil.copy(FIG, f"{D}/word/media/image2.png"); shutil.copy(sys.argv[3], f"{D}/word/media/image3.png")
r = f"{D}/word/_rels/document.xml.rels"; rs = open(r, encoding="utf8").read()
rs = rs.replace("</Relationships>", '<Relationship Id="rId11" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image2.png"/><Relationship Id="rId12" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image3.png"/></Relationships>'); open(r, "w", encoding="utf8").write(rs)
c = f"{D}/[Content_Types].xml"; cs = open(c, encoding="utf8").read()
if 'Extension="png"' not in cs: cs = cs.replace('<Default Extension="jpeg"', '<Default Extension="png" ContentType="image/png"/><Default Extension="jpeg"')
open(c, "w", encoding="utf8").write(cs)
print("ok", nid[0])
