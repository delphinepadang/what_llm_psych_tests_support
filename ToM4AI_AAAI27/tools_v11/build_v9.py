"""Build v9 (tracked, v1 -> v9, all by Delphine Dang) from the v7 tracked docx.
Usage: python3 build_v9.py v7_tracked.docx v9_tracked.docx
"""
import sys, zipfile
from lxml import etree
sys.path.insert(0, '/home/claude/work/tools')
from redline_engine import Redliner, q

FULL = {
    'What a Near-Human Average Hides':
    'Do Large Language Models Read Mental States Consistently? Assessing Mental-State Recognition Using the Reading the Mind in the Eyes Test',
    'This study investigated what a near-human':
    'In this psychological experiment, 21 large language models (LLMs) completed the revised Reading the Mind in the Eyes Test at default settings, each item presented five times in separate requests, to examine whether they read mental states consistently. Mean accuracy was close to a published adult mean (equivalence was not established) and model scores changed little between administrations, yet models changed their answers on 1.4% to 33.3% of items. Wrong answers were often repeated across requests and shared across models, and 11 of the 36 items would have failed the criteria used to select the items for people, although which items failed depended on the models. The models were thus consistent at the level of scores but not always at the level of items, which bears on claims that LLMs have theory of mind.',
    'LLMs have performed at or above human levels':
    'Theory of mind (ToM), attributing mental states to oneself and others, has been tested in non-human primates through their task choices (Premack and Woodruff 1978), and LLMs are now studied with psychological experiments in a similar way (Binz and Schulz 2023). In children, ToM, broadly the understanding of desires, emotions and beliefs, is shaped partly by mental-state language: mothers’ mental-state talk predicted children’s later ToM beyond their language ability and earlier ToM (Ruffman, Slade, and Crowe 2002). LLMs have performed at or above human levels on some ToM tasks but not others, such as detecting faux pas (Strachan et al. 2024), and minor task changes can lower their performance (reviewed by Ye et al. 2026). On the revised Reading the Mind in the Eyes Test (RMET), in which respondents choose which of four mental-state words best describes a photograph of the eye region (Baron-Cohen et al. 2001), GPT-4-class models have scored in line with or above adult norms (Elyoseph et al. 2024; Strachan et al. 2026), although GPT-4o fell below humans on inverted faces (Strachan et al. 2026).',
    'An average score cannot show how a model answers':
    'An average score cannot show how a model answers individual items. Survey-response theory contrasts answers that report a preexisting state with answers constructed from whatever considerations are salient when asked, which can change across repeated interviews (Zaller and Feldman 1992). LLM answers can change when identical requests are repeated (Dentella et al. 2024; Wang et al. 2024), but test scores cannot show this, or whether errors are systematic and responses meet the item-level criteria used to build the human test. Under the broad view of ToM, the RMET tests mental-state recognition; because many of its target words name emotions, whether it measures ToM in a narrower sense is debated (Oakley et al. 2016). In this psychological experiment, we gave the RMET to 21 LLMs from widely used model families at default settings, presented each item five times, and applied the human item-selection criteria.',
    'We measured accuracy (the proportion':
    'We measured accuracy (the proportion of answers choosing the consensus target word) and answer change (the percentage of items whose answer changed at least once across the five requests in a condition). A cell is a model’s five answers to one item in one condition; a run is its answers at the same request number. Accuracy was compared with the general-population adult mean of 26.2 of 36 (SD 3.6, n = 122; Baron-Cohen et al. 2001) using a Welch 95% CI from published summary statistics and an equivalence test (bounds ±1.8 items, half the human SD). An error was stable if a model chose the same wrong word in every request of a cell. We applied the original item-retention rule (at least 50% choosing the target and no incorrect word chosen by more than 25%) to the models’ responses (Appendix A). Analyses were exploratory and not preregistered; P values are two-sided, unadjusted permutation values unless stated (Appendix B).',
    'Accuracy. Models chose the target word':
    'Accuracy. Models chose the target word on 74% of items (26.7 of 36, SD 3.7 across models), 0.5 items above the adult mean (95% CI −1.3 to 2.3), but equivalence was not established (P = .073). Scores were largely reproducible across runs (median best–worst difference 2.8 percentage points; mean Kendall τb = .86; Appendix B).',
    'Answer change. Individual answers':
    'Answer change. Individual answers were less stable (Figure 1): models changed their answers on 1.4% to 33.3% of items, and the least and most changeable models both scored within one item of the adult mean. Accuracy was not reliably related to answer change (Spearman ρ = .05, P = .83; within developers, Table A1). OpenAI endpoints (Azure) changed answers more often than Anthropic endpoints (Databricks; 22.9% vs 5.8%, P = 2.0 × 10⁻⁴).',
    'Item-level patterns.':
    'Item-level patterns. Across developers (which avoids the built-in link between the two measures), answer change was only partly tied to item difficulty: OpenAI models changed answers more on items that Anthropic models found difficult (ρ = −.43, P = .008), but not the reverse (ρ = −.07, P = .67; Figure A1). Errors were often stable: in 59% of cells with any wrong answer, every request gave the same wrong word (Anthropic 77%, OpenAI 34%). Two models that both erred on an item chose the same wrong word 58% of the time (33% if the three wrong words were equally likely; one-sided P = 5.0 × 10⁻⁴), more often within than between developers (67% vs 52%, one-sided P = 5.0 × 10⁻⁴; Appendix B). The human item-retention rule would have excluded 11 items, each because one wrong word drew over 25% of responses; the count was robust (9–13 items), but which items failed depended on the models (Appendix B).',
    'A near-human average can thus support':
    'Whether the models read mental states consistently depends on the level examined: they did at the level of scores, but not always at the level of items. Most errors were repeated, as a stable response to each item would predict, yet some answers changed while averages held, as expected if answers are generated anew at each request (Zaller and Feldman 1992). If mental-state knowledge is built partly through language (Ruffman, Slade, and Crowe 2002), models trained largely on text may learn which words fit a face on average without applying them consistently to every face, the pattern observed here. As in comparative research, where task success need not show mental-state attribution (Heyes 1998), similar scores would indicate a human-like ability only if the test measured the same construct in models as in people (Demszky et al. 2023; Li et al. 2026).',
    'Limitations. The models were not randomly sampled':
    'Limitations. Testing at provider defaults reflects common usage; because default values were not recorded and each developer’s models were reached through one platform, differences between developers may reflect serving as well as the models. Whether people make the same errors, or would meet the criteria for every item in a new sample, is a question for future work with human item-level data. The models were not randomly sampled, and results describe one English prompt and these endpoints as accessed in September 2026. The five requests were sent seconds apart, so answer change reflects variation between repeated requests, not stability over time. The RMET materials are public, so prior training exposure cannot be excluded; accuracy close to the adult mean, rather than near-perfect, fits partial retrieval or human-like responding.',
}

EDITS = [
    # ---- Figure 1 caption: shorter
    ('Figure 1: Accuracy and answer change on the RMET', [
        ('averaged over conditions. Labels mark the least and most changeable models; dashed line',
         'averaged over conditions; dashed line'),
    ]),
    # ---- Table A1 note: within-developer correlations (moved from Results)
    ('Table A1: Accuracy (Acc.)', [
        ('OpenAI models were accessed through Azure OpenAI and all others through Databricks.',
         'OpenAI models were accessed through Azure OpenAI and all others through Databricks. Within developers, accuracy and answer change were not reliably related in the 11 Anthropic models (ρ = .32, P = .32); in the eight OpenAI models, more accurate models changed fewer answers (ρ = −.83, P = .014), partly because the two GPT-4 models were the most accurate and least changeable (Appendix B).'),
    ]),
    # ---- Appendix A: what the archived code sent
    ('The instruction mentions definitions in both conditions', [
        ('and the same template and settings are assumed. ',
         'and the same template and settings are assumed. In the archived code, each request contained only the model name, the system message and the user message, with the photograph attached as a base64-encoded PNG image that the code did not resize; no temperature, top-p, seed, maximum-length or reasoning parameter was passed, so each provider’s defaults applied. '),
    ]),
    # ---- Appendix B: permutation scheme and values for shared wrong words
    ('Item level: with all models pooled', [
        ('came from cells with the same wrong word in every request. ',
         'came from cells with the same wrong word in every request. Shared wrong words: when two models both erred on an item, the probability that they chose the same wrong word was .67 for models from the same developer and .52 for models from different developers. Both one-sided P values for shared wrong words come from 2,000 permutations that relabelled the three wrong words at random within each model’s cell, which keeps each model’s own consistency; 5.0 × 10⁻⁴ is the smallest P attainable. '),
    ]),
]

DEL_REFS = ['Röttger, P.;', 'Shu, B.;', 'Tosato, T.;']

NEW_REFS = [  # (insert after paragraph starting with, segments)
    ('Barrie, C.;', [
        ('Binz, M.; and Schulz, E. 2023. Using Cognitive Psychology to Understand GPT-3. ', False),
        ('Proceedings of the National Academy of Sciences', True),
        (', 120(6): e2218523120. doi.org/10.1073/pnas.2218523120.', False),
    ]),
    ('Elyoseph, Z.;', [
        ('Heyes, C. M. 1998. Theory of Mind in Nonhuman Primates. ', False),
        ('Behavioral and Brain Sciences', True),
        (', 21(1): 101–114. doi.org/10.1017/S0140525X98000703.', False),
    ]),
    ('Ouyang, S.;', [
        ('Premack, D.; and Woodruff, G. 1978. Does the Chimpanzee Have a Theory of Mind? ', False),
        ('Behavioral and Brain Sciences', True),
        (', 1(4): 515–526. doi.org/10.1017/S0140525X00076512.', False),
    ]),
    ('Röttger, P.;', [
        ('Ruffman, T.; Slade, L.; and Crowe, E. 2002. The Relation between Children’s and Mothers’ Mental State Language and Theory-of-Mind Understanding. ', False),
        ('Child Development', True),
        (', 73(3): 734–751. doi.org/10.1111/1467-8624.00435.', False),
    ]),
    ('Ye, H.;', [
        ('Zaller, J.; and Feldman, S. 1992. A Simple Theory of the Survey Response: Answering Questions versus Revealing Preferences. ', False),
        ('American Journal of Political Science', True),
        (', 36(3): 579–616. doi.org/10.2307/2111583.', False),
    ]),
]


FIG_SCALE = 0.95


def main(src, dst):
    zin = zipfile.ZipFile(src)
    root = etree.fromstring(zin.read('word/document.xml'))
    R = Redliner(root)
    log = []
    for prefix, new in FULL.items():
        p = R.find_para(prefix)
        n = R.rewrite(p, new)
        log.append((prefix, n))
    for prefix, reps in EDITS:
        p = R.find_para(prefix)
        old = R.ptext(p)
        new = old
        for a, b in reps:
            c = new.count(a)
            if c != 1:
                raise SystemExit('edit target %r found %d times in para %r' % (a[:50], c, prefix))
            new = new.replace(a, b)
        n = R.rewrite(p, new)
        log.append((prefix, n))
    for prefix, segs in NEW_REFS:
        p = R.find_para(prefix)
        R.insert_paragraph_after(p, segs)
        log.append(('ref after ' + prefix, 1))
    from redline_engine import delete_paragraph
    for prefix in DEL_REFS:
        delete_paragraph(R, R.find_para(prefix))
        log.append(('deleted ref ' + prefix, 1))
    # scale Figure 1 (an inserted drawing; size change needs no tracking)
    WP='http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
    A='http://schemas.openxmlformats.org/drawingml/2006/main'
    for dp in root.iter('{%s}docPr'%WP):
        if dp.get('name')=='Figure 1':
            inline=dp.getparent()
            for ext in list(inline.iter('{%s}extent'%WP))+list(inline.iter('{%s}ext'%A)):
                ext.set('cx',str(int(int(ext.get('cx'))*FIG_SCALE)))
                ext.set('cy',str(int(int(ext.get('cy'))*FIG_SCALE)))
    data = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
    zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
    for item in zin.infolist():
        zout.writestr(item, data if item.filename == 'word/document.xml' else zin.read(item.filename))
    zout.close()
    for l in log:
        print('%-55s %d change(s)' % l)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
