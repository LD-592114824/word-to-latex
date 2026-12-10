"""Create a CQU project after the document format and degree are confirmed."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil

import yaml


DEGREES = {
    'bachelor': ('bachelor', True),
    'master_academic': ('master', True),
    'master_professional': ('master', False),
    'doctor_academic': ('doctor', True),
    'doctor_professional': ('doctor', False),
}


@dataclass(frozen=True)
class PaperProfile:
    kind: str
    degree: str | None
    undergraduate_style: str | None = None
    blind_review: bool = False
    confidential: bool = False
    english_indexes: bool = False
    equation_index: bool = False
    bibliography_style: str = 'gbt7714-numerical'
    print_mode: str = 'auto'
    cover_blank_backs: bool = True

    @property
    def is_thesis(self) -> bool:
        return self.kind == 'thesis'

    @property
    def latex_type(self) -> tuple[str, bool]:
        return DEGREES[self.degree] if self.is_thesis else ('doctor', True)


def read_flag(options: dict, name: str, *, default: bool = False) -> bool:
    value = options.get(name, default)
    if not isinstance(value, bool):
        raise ValueError(f'{name} 必须为 true 或 false。')
    return value


def read_profile(path: Path) -> PaperProfile:
    try:
        config = yaml.safe_load(path.read_text(encoding='utf-8-sig')) or {}
    except yaml.YAMLError as error:
        raise ValueError(f'无法读取论文格式配置 {path.name}：{error}') from error
    doc = config.get('document') if isinstance(config, dict) else None
    if not isinstance(doc, dict):
        raise ValueError('请在配置文件中设置 document.type。')
    kind = doc.get('type')
    degree = doc.get('degree')
    if kind not in ('course_paper', 'thesis'):
        raise ValueError('请先确认课程论文或学位论文。选择学位论文时，一并确认本科、学硕、专硕、学博或专博。')
    if kind == 'thesis' and (not isinstance(degree, str) or degree not in DEGREES):
        raise ValueError('请确认学位，再把 document.degree 设为 ' + '、'.join(DEGREES) + '。')
    if kind == 'course_paper' and degree is not None:
        raise ValueError('课程论文请将 document.degree 留空。')
    undergraduate_style = doc.get('undergraduate_style')
    if degree == 'bachelor' and undergraduate_style not in ('science_engineering', 'humanities'):
        raise ValueError('请确认本科采用理工类还是文科类编号，填写 undergraduate_style。')
    if degree != 'bachelor' and undergraduate_style is not None:
        raise ValueError('undergraduate_style 用于本科论文。')
    blind_review = read_flag(doc, 'blind_review')
    confidential = read_flag(doc, 'confidential')
    if kind != 'thesis' and (blind_review or confidential):
        raise ValueError('blind_review 和 confidential 用于学位论文。')
    latex = config.get('latex', {})
    if not isinstance(latex, dict):
        raise ValueError('latex 配置必须是键值表。')
    style = latex.get('bibliography_style', 'gbt7714-numerical')
    if style not in ('gbt7714-numerical', 'cqunumerical'):
        raise ValueError('bibliography_style 可选 gbt7714-numerical 或 cqunumerical。')
    print_mode = latex.get('print_mode', 'auto')
    if print_mode not in ('auto', 'oneside', 'twoside'):
        raise ValueError('print_mode 可选 auto、oneside 或 twoside。')
    return PaperProfile(kind=kind, degree=degree, undergraduate_style=undergraduate_style,
                        blind_review=blind_review, confidential=confidential,
                        english_indexes=read_flag(latex, 'english_indexes'),
                        equation_index=read_flag(latex, 'equation_index'),
                        bibliography_style=style, print_mode=print_mode,
                        cover_blank_backs=read_flag(latex, 'cover_blank_backs', default=True))


def template_path(root: Path) -> Path:
    return root / 'template/raem_course_paper_latex'


THESIS_TITLE_PAGES = r'''
\IfFileExists{contents/outer-cover.pdf}{%
  \includepdf[pages=-,pagecommand={\thispagestyle{empty}}]{contents/outer-cover.pdf}%
}{}
\IfFileExists{contents/title-pages.pdf}{%
  \includepdf[pages=-,pagecommand={\thispagestyle{empty}}]{contents/title-pages.pdf}%
}{\makecover}
\IfFileExists{contents/approved-declaration.pdf}{%
  \clearpage
  \includepdf[pages=-,pagecommand={\thispagestyle{empty}}]{contents/approved-declaration.pdf}%
}{}
'''

BLIND_TITLE_PAGES = r'''
\IfFileExists{contents/blind-outer-cover.pdf}{%
  \includepdf[pages=-,pagecommand={\thispagestyle{empty}}]{contents/blind-outer-cover.pdf}%
}{}
\IfFileExists{contents/blind-title-pages.pdf}{%
  \includepdf[pages=-,pagecommand={\thispagestyle{empty}}]{contents/blind-title-pages.pdf}%
}{\makecover}
'''

COMPONENTS = ('appendix.tex', 'achievements.tex', 'dataset.tex', 'ack.tex',
              'denotation.tex', 'abbreviate.tex')
REVIEW_OMISSIONS = {'achievements.tex', 'dataset.tex', 'ack.tex'}
THESIS_PDF_PAGES = ('outer-cover.pdf', 'title-pages.pdf', 'approved-declaration.pdf')
BLIND_PDF_PAGES = ('blind-outer-cover.pdf', 'blind-title-pages.pdf')
CONFIDENTIAL_PDF_PAGES = tuple(f'confidential-{name}' for name in THESIS_PDF_PAGES)


def selected_pages(profile: PaperProfile) -> tuple[str, ...]:
    if not profile.is_thesis:
        return ()
    if profile.blind_review:
        return BLIND_PDF_PAGES
    return CONFIDENTIAL_PDF_PAGES if profile.confidential else THESIS_PDF_PAGES


def title_pages_source(profile: PaperProfile) -> str:
    if profile.blind_review:
        return BLIND_TITLE_PAGES
    source = THESIS_TITLE_PAGES
    if profile.confidential:
        for name in THESIS_PDF_PAGES:
            source = source.replace(f'contents/{name}', f'contents/confidential-{name}')
    return source


def main_source(profile: PaperProfile, chapter_numbers: tuple[int, ...]) -> str:
    degree, academic = profile.latex_type
    options = (f'type={degree},academic={str(academic).lower()},bilinguallist=apart,'
               f'printmode={profile.print_mode},openany')
    if profile.blind_review:
        options += ',blindtrail'
    if profile.undergraduate_style == 'humanities':
        options += ',liberalformat'
    if profile.confidential:
        options += ',secret'
    mode = 'thesis' if profile.is_thesis else 'coursepaper'
    lines = [r'% !TeX program = xelatex', rf'\documentclass[{options}]{{cquthesis}}',
             r'\usepackage{cquthesis}', r'\graphicspath{{figures/}}',
             rf'\cqudocumenttype{{{mode}}}', r'\setcitestyle{super,square,comma}',
             r'\setlength{\cquunifiedbaselineskip}{20pt}',
             r'\renewcommand{\normalsize}{\cqunormallinespacing}', r'\setstretch{1.0}']
    if profile.is_thesis:
        lines += [r'\AtEndPreamble{\setmainfont{Times New Roman}\setsansfont{Times New Roman}}']
        if degree != 'bachelor':
            lines += [r'\geometry{bottom=25mm,footskip=10mm}']
            if not profile.cover_blank_backs:
                lines += [r'\cqucoverblankbacksfalse']
    lines += [r'\begin{document}', r'\normalsize', r'\input{contents/cover-info}',
              r'\input{contents/frontmatter_setup}']
    if profile.is_thesis:
        lines += [r'\hypersetup{pageanchor=false}']
        lines += title_pages_source(profile).strip().splitlines()
    lines += [r'\frontmatter']
    if profile.is_thesis:
        lines += [r'\hypersetup{pageanchor=true}']
    lines += [r'\makeabstract',
              r'\setlength{\cftbeforetoctitleskip}{0pt}',
              r'\setlength{\cftaftertoctitleskip}{20pt}', r'\tableofcontents',
              r'\cquListPage{插图索引}{\listoffigures}',
              r'\cquListPage{表格索引}{\listoftables}']
    if profile.english_indexes:
        lines += [r'\cquListPage{List of Figures}{\listoffiguresEN}',
                  r'\cquListPage{List of Tables}{\listoftablesEN}']
    if profile.equation_index:
        lines += [r'\cquListPage{重要算式索引}{\listofequations}']
        if profile.english_indexes:
            lines += [r'\cquListPage{List of Equations}{\listofequationsEN}']
    lines += [r'\IfFileExists{contents/denotation.tex}{\input{contents/denotation}}{}',
              r'\IfFileExists{contents/abbreviate.tex}{\input{contents/abbreviate}}{}',
              r'\mainmatter', r'\normalsize']
    lines += [rf'\include{{contents/chapter{n}}}' for n in chapter_numbers]
    if not profile.is_thesis:
        lines += [r'\backmatter']
    lines += [r'\IfFileExists{ref/refs.bib}{%',
              rf'  \bibliographystyle{{{profile.bibliography_style}}}%',
              r'  \bibliography{ref/refs}%', '}{}',
              r'\input{contents/backmatter_setup}', r'\end{document}']
    return '\n'.join(lines) + '\n'


def make_project(root: Path, profile: PaperProfile, title_tex: str = '',
                 chapter_numbers: tuple[int, ...] = (), *, replace: bool = False) -> Path:
    output = root / 'output'
    project = output / 'project'
    if project.resolve() != root.resolve() / 'output/project':
        raise ValueError(f'Unexpected project directory: {project.resolve()}')
    if project.exists():
        if not replace:
            raise FileExistsError(f'{project} 已存在。请在本工程继续编辑，或为另一篇论文使用新的工作目录。')
        shutil.rmtree(project)
    for subdir in ('contents', 'figures', 'ref'):
        (project / subdir).mkdir(parents=True, exist_ok=True)

    template = template_path(root)
    for src in template.iterdir():
        if src.is_file() and (src.suffix in {'.cls', '.cfg', '.sty', '.bst'}
                              or src.name.startswith('LICENSE')
                              or src.name in {'.latexmkrc', 'README_FORMAT_PROFILES.md',
                                              'README_THESIS_COMPONENTS.md'}):
            shutil.copy2(src, project)
    shutil.copy2(root / 'runtime/ctexopts.cfg', project)
    if profile.is_thesis:
        shutil.copy2(template / 'figures/CQUbadge.pdf', project / 'figures')
    for name in (*COMPONENTS, *selected_pages(profile)):
        if profile.blind_review and name in REVIEW_OMISSIONS:
            continue
        supplied = root / 'input' / name
        if supplied.is_file():
            shutil.copy2(supplied, project / 'contents')
    shutil.copytree(template / 'examples/components', project / 'examples/components')
    (project / 'tools').mkdir()
    shutil.copy2(root / 'scripts/sort_abbreviations.py', project / 'tools')

    refs = root / 'input/references.bib'
    if refs.is_file():
        shutil.copy2(refs, project / 'ref/refs.bib')
    (project / 'main.tex').write_text(main_source(profile, chapter_numbers), encoding='utf-8')
    cover = (template / 'contents/cover-info.tex').read_text(encoding='utf-8')
    cover = cover.replace('中文论文题名待填写', title_tex) if title_tex else cover
    (project / 'contents/cover-info.tex').write_text(cover, encoding='utf-8')
    shutil.copy2(template / 'contents/frontmatter-blank.tex', project / 'contents/frontmatter_setup.tex')
    shutil.copy2(template / 'contents/backmatter_setup.tex', project / 'contents')
    return project
