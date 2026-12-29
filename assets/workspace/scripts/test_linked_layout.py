"""Cross-page regression on a disposable project using the bundled template."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import float_layout as fl
import layout_search as ls
import linked_layout as ll
from paper_profile import PaperProfile, make_project

ROOT = Path(__file__).resolve().parents[1]
MAIN = r"""\documentclass[type=master,academic=true,bilinguallist=off,printmode=auto,openright,graduateformat]{cquthesis}
\usepackage{cquthesis}
\graphicspath{{figures/}}
\cqudocumenttype{thesis}
\renewcommand{\normalsize}{\cqunormallinespacing}
\setstretch{1.0}
\begin{document}
\mainmatter
\normalsize
\include{contents/chapter1}
\cquFinishMainChapters
\end{document}
"""
units = [r'\chapter{排版测试}', r'\section{连续段落与测量}']


def fig(n, w=145):
    return r"""\begin{figure}[H]% cqu-auto
\centering
\cquFigureSourceWidth{bingham_hb_curve.png}{150mm}
\cqufigureimage{full}{WIDTHmm}{bingham_hb_curve.png}
\cqufigurecaption{样例曲线N}{样例曲线N}{Sample curve N}
\label{fig:N}
\end{figure}""".replace('WIDTH', str(w)).replace('N', str(n))


table = r"""\begin{cqutable}[H]% cqu-auto
\cqubicaption{示例数值}{Sample values}
\label{tab:A}
\begin{tabular}{cc}
\toprule
甲 & 乙 \\
\midrule
1 & 2 \\
3 & 4 \\
\bottomrule
\end{tabular}
\end{cqutable}"""
for n in range(1, 5):
    ref = '如图~\\ref{fig:' + str(n) + '} 所示，' + (r'表~\ref{tab:A} 列出数值，' if n == 2 else '')
    units.append(ref + '本段用于检验多页文稿中对象相对位置的变化。' * 5)
    units.append(fig(n))
    if n == 2:
        units.append(table)
    units.append('成稿中的图表按正文引用顺序排列，移动时保留整个自然段。' * 4)
    units.append('核验页末的剩余空间，并保留原始图形的比例。' * 3)
t = '\n\n'.join(units) + '\n'


class LinkedPages(unittest.TestCase):
    def test_config(self):
        for name in ('migration_config.yaml', 'template/raem_course_paper_latex/layout-policy.yaml'):
            opts = fl.options(ROOT, ROOT / name)
            self.assertTrue(opts['linked_pages'])
            self.assertEqual(opts['linked_beam'], 6)
            self.assertFalse(opts['allow_legacy_h'])
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / 'policy.yaml'
            for setting in (
                'linked_pages: "false"',
                'linked_beam: 0',
                'linked_beam: 33',
                'linked_beam: true',
            ):
                cfg.write_text('layout_policy:\n  ' + setting + '\n', encoding='utf8')
                with self.assertRaises(ValueError):
                    fl.options(ROOT, cfg)

    def test_continuation(self):
        tails = {1: {'gap_bp': 48}}
        self.assertEqual(ll.paragraph_rows((0, 532), (1, 112), tails, 80, 580, 20), 7)

    def test_limits(self):
        image = ll.Float('A', '', 1, (1,), 40, 1, 130, 130, 120, 130, 1, 0, 0)
        self.assertEqual(
            ll.choices(image, {'_flex': 10}), [(0, 120, 130), (5, 114, 136.5), (10, 108, 143)]
        )
        self.assertIsNone(ll.fit([image], 0, 144, 149, 147, {'_flex': 10}))
        self.assertEqual(ll.fit([image], 0, 125, 140, 135, {'_flex': 10})[2], [0])

    @unittest.skipUnless(shutil.which('xelatex'), 'XeLaTeX required')
    def test_export_and_compile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ('scripts', 'runtime', 'template'):
                shutil.copytree(
                    ROOT / directory, root / directory, ignore=shutil.ignore_patterns('__pycache__')
                )
            (root / 'input').mkdir()
            p = make_project(
                root,
                PaperProfile('thesis', 'master_academic', declaration_version='public'),
                chapter_numbers=(1,),
            )
            shutil.copy2(
                ROOT / 'template/raem_course_paper_latex/figures/bingham_hb_curve.png', p / 'figures'
            )
            (p / 'main.tex').write_text(MAIN, encoding='utf8')
            chapter = p / 'contents/chapter1.tex'
            chapter.write_text(t, encoding='utf8')
            policy = p / 'layout-policy.yaml'
            cfg = fl.options(p, policy)
            ls.assemble(p, shutil.which('xelatex'), os.environ.copy())
            initial = fl.audit(p, cfg)
            self.assertTrue(initial['over_pages'])
            obj = {o['key']: o for o in initial['objects']}
            self.assertEqual(len(obj), 5)

            def proposals(text=t, report=initial, **settings):
                return ls.linked_candidates(text, obj, dict(cfg, **settings), fl.ENV, fl.LABEL, report)

            self.assertFalse(proposals(linked_pages=False))
            self.assertFalse(proposals(report=dict(initial, paragraphs=[])))
            self.assertFalse(proposals(t.replace('% cqu-auto', '')))
            self.assertFalse(proposals(t.replace('如图', r'\[x=0\]如图')))
            _, _, _, meta = ls.eligible(t, obj, dict(cfg, locked=['fig:1']), fl.ENV, fl.LABEL)
            first = ll.measure(t, obj, meta, cfg, initial, ls).floats[0]
            self.assertEqual(first.slots, (first.position,))
            self.assertFalse(first.scale)
            self.assertFalse(proposals(report=dict(initial, paragraphs=initial['paragraphs'][:-1])))
            self.assertFalse(proposals(locked=list(obj)))
            self.assertTrue(proposals(text=t + '\n'))
            invalid = list(initial['paragraphs'])
            serial, a, _b = invalid[-1]
            invalid[-1] = (serial, a, [999, 100])
            self.assertFalse(proposals(report=dict(initial, paragraphs=invalid)))
            plans = proposals(linked_beam=1)
            self.assertEqual(len(plans), 1)
            build = root / 'build'
            subprocess.run(
                [
                    sys.executable,
                    '-B',
                    str(p / 'tools/float_layout.py'),
                    str(p),
                    str(build),
                    '--config',
                    str(policy),
                    '--optimize',
                ],
                check=True,
            )
            final = fl.gate(p, build, policy)
            report = json.loads((build / 'float_layout.json').read_text('utf8'))
            self.assertIn('跨页联动', report['selected'])
            trace = json.loads((build / 'flow_candidates.json').read_text('utf8'))['chapter1.tex']
            self.assertTrue(
                any(row.get('method') == 'linked' and row['page_transitions'] > 0 for row in trace)
            )
            self.assertNotIn(r'\cquFigureFlex', chapter.read_text('utf8'))
            self.assertFalse(final['over_pages'] or final['issues'])
            self.assertEqual(ls.inventory(initial), ls.inventory(final))
            self.assertEqual(
                ls.fingerprint(t, fl.ENV, fl.LABEL),
                ls.fingerprint(chapter.read_text('utf8'), fl.ENV, fl.LABEL),
            )


if __name__ == '__main__':
    unittest.main()
