#!/usr/bin/env python3
"""v12: built on v11 (same base: the v7 tracked docx), so the tracked copy is one v1 -> v12 redline.
Changes: Method rewritten in six stages, each choice with its reason and source; Results rewritten as
finding -> number -> what it means; published human item baseline (Higgins et al. 2025, 2023);
existence claim for accuracy vs consistency; aggregation clause; workshop-theme link; P values
without superscript minus; full author lists in references.
Usage: python3 build_v12.py v7_tracked.docx out_tracked.docx
"""
import sys, os, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lxml import etree
import build_v11  # noqa: F401  (applies the v11 settings to build_v10)
import build_v10 as m
from redline_engine import Redliner, q, delete_paragraph

# ---------------------------------------------------------------- Abstract
m.FULL['This study investigated what a near-human'] = (
    'Large language models (LLMs) have scored at or above adult norms on the Reading the Mind in the Eyes Test (RMET), but a score alone cannot show whether a model reads mental states consistently. '
    'In this psychological experiment, 21 LLMs completed the RMET at default settings, each item given five times in separate requests. '
    'Accuracy was near a published adult mean and scores were stable, yet models changed answers on 1.4% to 33.3% of items, even at similar accuracy. '
    'Errors were systematic: wrong answers were often repeated and shared across models, especially within developers, and 11 of 36 items would have failed the criteria used to select items for people. '
    'Near-human, reproducible scores can coexist with changing answers and systematic errors, bearing on claims that LLMs have theory of mind.')

# ---------------------------------------------------------------- Introduction P1 and P3
m.FULL['LLMs have performed at or above human levels'] = (
    'Theory of mind (ToM), attributing mental states to oneself and others, has been tested in non-human primates through their task choices (Premack and Woodruff 1978), and LLMs are now studied with psychological experiments in a similar way (Binz and Schulz 2023). '
    'LLMs have performed at or above human levels on some ToM tasks but not others (Strachan et al. 2024), and minor task changes can lower performance (reviewed by Ye et al. 2026). '
    'On the revised RMET, which asks which of four mental-state words best describes a photograph of the eyes (Baron-Cohen et al. 2001), GPT-4-class models have scored at or above adult norms (Elyoseph et al. 2024; Strachan et al. 2026), and the latter found GPT-4o’s errors consistent across trials. '
    'Yet a score records correct answers, not whether they would recur. '
    'We therefore ask: do LLMs read mental states consistently?')
m.INTRO3 = ('We contribute (1) a comparison of the consistency of scores and of item answers; '
  '(2) the human RMET item-selection criteria applied to model responses, with a published human baseline; and '
  '(3) evidence that errors are shared across models, more so within developers.')

# ---------------------------------------------------------------- Introduction P2 (RMET item check and Oakley move to Method)
m.FULL['An average score cannot show how a model answers'] = (
    'In children, ToM is shaped partly by mental-state language: mothers’ mental-state talk predicted children’s later ToM beyond their language ability and earlier ToM (Ruffman, Slade, and Crowe 2002). '
    'In survey-response theory, answers may report a preexisting state or be constructed from whatever is salient when asked, and so change on repetition (Zaller and Feldman 1992).')

# ---------------------------------------------------------------- Method: six stages (replace the two v7 paragraphs)
for k in ['We measured accuracy (the proportion']:
    m.FULL.pop(k)
m.EDITS[:] = [e for e in m.EDITS if not e[0].startswith('We assessed 22 multimodal LLM endpoints')]

METHOD = [
    ('Stage 1: Test. ',
     'The revised RMET has 36 eye-region photographs, each with a target word and three foils matched in emotional valence where possible. '
     'Items were kept only if, among 225 adults, at least 50% chose the target and no foil drew more than 25% (4 of 40 failed; Baron-Cohen et al. 2001). '
     'We used the published items and key.'),
    ('Stage 2: Models. ',
     'We tested 22 multimodal endpoints (named services, not fixed model versions) from four developers, covering widely used families. '
     'Endpoints failing over 50% of calls were excluded so that every model answered nearly every item, leaving 21: OpenAI 8, Anthropic 11, Google 1 and Meta 1 (Table A1).'),
    ('Stage 3: Administration. ',
     'Each request held a one-line system message, the standard instruction, one photograph and its four words, asking for one word (Appendix A). '
     'Requests were separate calls without conversation history, because earlier answers in a conversation can shape later ones (Dentella et al. 2024). '
     'Each item was sent five times in succession (median 14 s, first to last), as in studies of answer stability (Wang et al. 2024), first without, then with, word definitions, mirroring the optional glossary for people (7,560 calls, 11–12 September 2026). '
     'Sampling settings stayed at provider defaults, as in everyday use, because fixed low values do not guarantee identical outputs (Barrie et al. 2026; Ouyang et al. 2025) and psychologists are advised to sample repeated responses rather than set temperature to 0 (Demszky et al. 2023); defaults were not recorded.'),
    ('Stage 4: Measures. ',
     'Answers were parsed for 99.9% of calls, the rest treated as missing. '
     'Accuracy is the share of answers giving the target. '
     'A cell is a model’s five answers to one item in one condition; answer change is the share of cells whose answer changed at least once (cf. Dentella et al. 2024). '
     'An error was stable if all five answers in a cell gave the same wrong word, and shared if two models that both erred on an item chose the same wrong word (chance: 33%).'),
    ('Stage 5: Analysis. ',
     'General-population adults (n = 122, mean 26.2 of 36, SD 3.6; Baron-Cohen et al. 2001) were a reference point, not a matched group. '
     'We report a Welch 95% CI for the difference and an equivalence test (Lakens 2017) with bounds of ±1.8 items (half the adult SD), an intraclass correlation for stability (Shrout and Fleiss 1979), and permutation tests, as models are not a random sample. '
     'Analyses were exploratory; tests are two-sided unless stated.'),
    ('Stage 6: What the design can show. ',
     'Comparing items with people needs human item-level data, taken here from published samples (Higgins et al. 2025). '
     'Because the photographs and key are public, training exposure cannot be excluded: full retrieval would predict near-perfect accuracy, but near-adult accuracy fits partial retrieval or human-like responding. '
     'The RMET concerns recognising mental states from the eyes, not ToM as a whole (Oakley et al. 2016).'),
]

# ---------------------------------------------------------------- Results: finding -> number -> meaning
for k in ['Accuracy. Models chose the target word', 'Answer change. Individual answers', 'Item-level patterns.']:
    m.FULL.pop(k)

RES_BEFORE_FIG = [
    ('Scores were near the adult mean and stable. ',
     'Models chose the target on 74% of items (26.7 of 36, SD 3.7), 0.5 items above the adult mean (95% CI −1.3 to 2.3; equivalence not established, P = .073). '
     'Scores barely moved between runs (intraclass correlation .97). '
     'By their totals, models resemble consistent, typical adult respondents.'),
    ('Item answers were not stable. ',
     'Models changed answers on 1.4% to 33.3% of items (Figure 1), a range found even among the five models scoring within one item of the adult mean; accuracy did not predict answer change overall (ρ = .05), though it did within OpenAI (Table A1). '
     'A near-human score thus does not show whether a model would label the same face the same way again.'),
]
RES_AFTER_FIG = [
    ('Errors were systematic and shared. ',
     'In 59% of cells with a wrong answer, all five answers gave the same wrong word. '
     'Models that both erred on an item chose the same wrong word 58% of the time, against 33% by chance, and more so within developers (67% vs 52%; both one-sided P = .0005). '
     'Models, especially related ones, thus misread some faces alike, beyond one model (Strachan et al. 2026).'),
    ('Many items lacked a consensus answer. ',
     'Under the human retention rule, 11 of 36 items would be excluded (9–13 across subsets), all because a foil drew over 25%, against 2–4 per large adult sample (Higgins et al. 2025) and nearly a quarter in a representative US sample (Higgins et al. 2023). '
     'Part of this ambiguity is shared with people: four of the five items that fail repeatedly in those samples also failed in models (items 10, 17, 19, 25; 1.5 expected by chance, one-sided P = .023). '
     'The other seven appear specific to models.'),
]

# ---------------------------------------------------------------- Discussion and Conclusion
m.FULL['A near-human average can thus support'] = (
    'Whether LLMs read mental states consistently depends on the level examined. '
    'Totals are steadier than single answers in people too, but models with similar totals differed widely in answer change, and near-human totals hid items without a consensus answer. '
    'Repeated errors fit a stable response to each item; changing answers under stable averages fit answers constructed anew at each request (Zaller and Feldman 1992). '
    'If mental-state knowledge is built partly through language (Ruffman, Slade, and Crowe 2002), text-trained models may learn which words fit a face on average without applying them consistently.')

m.DISC2 = ('Near-human scores therefore invite, but do not by themselves justify, the attribution of human-like mental-state reading; an average can create that impression. '
  'As task success need not show mental-state attribution in animals (Heyes 1998), similar scores would indicate a human-like ability only if the test measured the same construct in models and people (Demszky et al. 2023; Li et al. 2026).')

m.CONCL = ('Asking whether LLMs score like people on the RMET differs from asking whether they read mental states consistently. '
  'For psychological research applying human tests to LLMs, our results suggest reporting item-level consistency alongside scores, checking items against the test’s own construction criteria, and treating models from the same developer as related respondents. '
  'Whether models’ preferred wrong words match people’s remains to be tested.')

# ---------------------------------------------------------------- Appendix B: font fix, Higgins details, per-developer note
def _fix(s):
    return s.replace('5.0 × 10⁻⁴ is the smallest P attainable', '.0005 is the smallest P attainable').replace('P = 2.0 × 10⁻⁴', 'P = .0002')
m.EDITS[:] = [(pre, [(a, _fix(b)) for a, b in reps]) for pre, reps in m.EDITS]
m.EDITS.append(('Item level: with all models pooled', [
    ('and 10 to 12 when each model was left out in turn.',
     'and 10 to 12 when each model was left out in turn; counting per developer avoids treating related models as independent. '
     'All 11 failing items had a foil above 25%, and six of them also had fewer than 50% target responses. '
     'Human item baseline: of the five items that failed the consensus criteria in more than one of nine large adult samples (items 10, 17, 19, 23 and 25; Higgins et al. 2025), four also failed in models; with 11 of 36 items failing, 1.5 would be expected by chance (one-sided hypergeometric P = .023). Item 23 passed in models (target .79, top foil .21).'),
]))

# ---------------------------------------------------------------- References: new (verified at Crossref, 26 Nov 2026) and full author lists
m.NEW_REFS += [
    ('Heyes, C. M.', [
        ('Higgins, W. C.; Ross, R. M.; Langdon, R.; and Polito, V. 2023. The “Reading the Mind in the Eyes” Test Shows Poor Psychometric Properties in a Large, Demographically Representative U.S. Sample. ', False),
        ('Assessment', True),
        (', 30(6): 1777–1789. doi.org/10.1177/10731911221124342.', False),
    ]),
    ('Higgins, W. C.; Ross, R. M.', [
        ('Higgins, W. C.; Savalei, V.; Polito, V.; and Ross, R. M. 2025. Reading the Mind in the Eyes Test Scores Demonstrate Poor Structural Properties in Nine Large Non-Clinical Samples. ', False),
        ('Assessment', True),
        (', 33(2): 204–220. doi.org/10.1177/10731911251328604.', False),
    ]),
    ('Higgins, W. C.; Savalei, V.', [
        ('Lakens, D. 2017. Equivalence Tests: A Practical Primer for t Tests, Correlations, and Meta-Analyses. ', False),
        ('Social Psychological and Personality Science', True),
        (', 8(4): 355–362. doi.org/10.1177/1948550617697177.', False),
    ]),
    ('Ruffman, T.;', [
        ('Shrout, P. E.; and Fleiss, J. L. 1979. Intraclass Correlations: Uses in Assessing Rater Reliability. ', False),
        ('Psychological Bulletin', True),
        (', 86(2): 420–428. doi.org/10.1037/0033-2909.86.2.420.', False),
    ]),
]
m.EDITS += [
    ('Demszky, D.;', [('Yeager, D. S.; et al. 2023.',
        'Yeager, D. S.; Bryan, C. J.; Clapper, M.; Chandhok, S.; Eichstaedt, J. C.; Hecht, C.; Jamieson, J.; Johnson, M.; Jones, M.; Krettek-Cobb, D.; Lai, L.; JonesMitchell, N.; Ong, D. C.; Dweck, C. S.; Gross, J. J.; and Pennebaker, J. W. 2023.')]),
    ('Strachan, J. W. A.; Albergo', [('Borghini, G.; et al. 2024.',
        'Borghini, G.; Pansardi, O.; Scaliti, E.; Gupta, S.; Saxena, K.; Rufo, A.; Panzeri, S.; Manzi, G.; Graziano, M. S. A.; and Becchio, C. 2024.')]),
    ('Strachan, J. W. A.; Pansardi', [('Celotto, M.; et al. 2026.',
        'Celotto, M.; Scaliti, E.; Saxena, K.; Yi, C.; Manzi, F.; Rufo, A.; Manzi, G.; Graziano, M. S. A.; Panzeri, S.; and Becchio, C. 2026.')]),
    ('Wang, L.; Chen, X.', [('Deng, X. W.; et al. 2024.',
        'Deng, X. W.; Wen, H.; You, M. K.; Liu, W. Z.; Li, Q.; and Li, J. 2024.')]),
]


def restructure(R):
    """Method and Results: insert the new paragraphs, then delete the v7 ones (tracked)."""
    def add_after(anchor, paras, first_src, rest_src):
        prev = anchor
        for i, (head, body) in enumerate(paras):
            prev = R.insert_paragraph_after(prev, [(head, True), (body, False)],
                                            ppr_src=first_src if i == 0 else rest_src)
        return prev
    m_p1 = R.find_para('We assessed 22 multimodal LLM endpoints')
    m_p2 = R.find_para('We measured accuracy (the proportion')
    add_after(R.find_para('Method'), METHOD, m_p1, m_p2)
    r1 = R.find_para('Accuracy. Models chose the target word')
    r2 = R.find_para('Answer change. Individual answers')
    r3 = R.find_para('Item-level patterns.')
    add_after(R.find_para('Results'), RES_BEFORE_FIG, r1, r2)
    add_after(R.find_para('Figure 1: Accuracy and answer change'), RES_AFTER_FIG, r3, r3)
    for p in (m_p1, m_p2, r1, r2, r3):
        delete_paragraph(R, p)


_orig_main = m.main


class _R(Redliner):
    ALIAS = {'In children, ToM, broadly': 'In children, ToM is shaped'}

    def find_para(self, prefix):
        return Redliner.find_para(self, self.ALIAS.get(prefix, prefix))


m.Redliner = _R


def main(src, dst):
    # run the v11 pipeline into a temp file, then restructure on top
    tmp = dst + '.tmp.docx'
    _orig_main(src, tmp)
    zin = zipfile.ZipFile(tmp)
    root = etree.fromstring(zin.read('word/document.xml'))
    R = Redliner(root)
    restructure(R)
    data = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
    zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
    for item in zin.infolist():
        zout.writestr(item, data if item.filename == 'word/document.xml' else zin.read(item.filename))
    zout.close()
    os.remove(tmp)
    print('v12: Method (6 stages) and Results (4 findings) rewritten as new tracked paragraphs')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
