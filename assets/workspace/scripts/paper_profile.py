"""Create a CQU project after the document format and degree are confirmed."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil

import yaml
from thesis_dataset import source_for
from appendix_parts import FILES as APPENDIX_FILES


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
    cover_blank_backs: bool | None = None
    declaration_version: str | None = None
    submission: str = 'draft'

    @property
    def is_thesis(self) -> bool:
        return self.kind == 'thesis'

    @property
    def latex_type(self) -> tuple[str, bool]:
        return DEGREES[self.degree] if self.is_thesis else ('doctor', True)

    @property
    def is_graduate(self) -> bool:
        return self.is_thesis and self.degree != 'bachelor'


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
    declaration_version = doc.get('declaration_version')
    if declaration_version not in (None, 'public', 'embargoed', 'confidential'):
        raise ValueError('declaration_version 可选 public、embargoed 或 confidential。')
    if declaration_version is not None and (degree in (None, 'bachelor') or blind_review):
        raise ValueError('declaration_version 用于包含署名材料的研究生学位论文。')
    if declaration_version is not None and confidential != (declaration_version == 'confidential'):
        raise ValueError('涉密声明版本须与 document.confidential 一致。')
    submission = doc.get('submission', 'draft')
    if submission not in ('draft', 'archive'):
        raise ValueError('document.submission 可选 draft 或 archive。')
    if submission == 'archive' and (degree in (None, 'bachelor') or blind_review or declaration_version is None):
        raise ValueError('研究生正式归档需使用署名版，并确认声明版本。')
    latex = config.get('latex', {})
    if not isinstance(latex, dict):
        raise ValueError('latex 配置必须是键值表。')
    style = latex.get('bibliography_style', 'gbt7714-numerical')
    if style not in ('gbt7714-numerical', 'cqunumerical'):
        raise ValueError('bibliography_style 可选 gbt7714-numerical 或 cqunumerical。')
    print_mode = latex.get('print_mode', 'auto')
    if print_mode not in ('auto', 'oneside', 'twoside'):
        raise ValueError('print_mode 可选 auto、oneside 或 twoside。')
    blank_backs = latex.get('cover_blank_backs')
    if blank_backs is not None:
        blank_backs = read_flag(latex, 'cover_blank_backs')
    return PaperProfile(kind=kind, degree=degree, undergraduate_style=undergraduate_style,
                        blind_review=blind_review, confidential=confidential,
                        english_indexes=read_flag(latex, 'english_indexes'),
                        equation_index=read_flag(latex, 'equation_index'),
                        bibliography_style=style, print_mode=print_mode,
                        cover_blank_backs=blank_backs, declaration_version=declaration_version,
                        submission=submission)


def template_path(root: Path) -> Path:
    return root / 'template/raem_course_paper_latex'


THESIS_TITLE_PAGES = r'''
\IfFileExists{contents/outer-cover.pdf}{%
  \cquIncludePrintFrontPDF{contents/outer-cover.pdf}%
}{}
\IfFileExists{contents/title-pages.pdf}{%
  \cquIncludePrintFrontPDF{contents/title-pages.pdf}%
}{\makecover}
'''

BLIND_TITLE_PAGES = r'''
\IfFileExists{contents/blind-outer-cover.pdf}{%
  \cquIncludePrintFrontPDF{contents/blind-outer-cover.pdf}%
}{}
\IfFileExists{contents/blind-title-pages.pdf}{%
  \cquIncludePrintFrontPDF{contents/blind-title-pages.pdf}%
}{\makecover}
'''

COMPONENTS = (*APPENDIX_FILES, 'ack.tex', 'denotation.tex', 'abbreviate.tex')
REVIEW_OMISSIONS = {*APPENDIX_FILES, 'ack.tex'}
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
    form = 'confidential-approved-declaration.pdf' if profile.confidential else 'approved-declaration.pdf'
    if profile.submission == 'archive':
        cover = 'confidential-outer-cover.pdf' if profile.confidential else 'outer-cover.pdf'
        source = (
            rf'\IfFileExists{{contents/{cover}}}{{}}{{\ClassError{{cquthesis}}'
            rf'{{Missing university outer cover: {cover}}}{{Provide the approved cover PDF.}}}}'
            + '\n' + source
        )
        draft = (
            rf'\ClassError{{cquthesis}}{{Missing signed declaration: {form}}}'
            '{Provide the signed university form.}'
        )
    elif profile.declaration_version == 'public':
        draft = r'\cquauthpage'
    else:
        draft = ''
    return source + (
        rf'\IfFileExists{{contents/{form}}}{{\cquIncludePrintFrontPDF{{contents/{form}}}}}{{{draft}}}' + '\n'
    )


def main_source(profile: PaperProfile, chapter_numbers: tuple[int, ...]) -> str:
    degree, academic = profile.latex_type
    chapter_start = 'openright' if profile.is_thesis else 'openany'
    index_mode = 'apart' if profile.english_indexes else 'off'
    options = (f'type={degree},academic={str(academic).lower()},bilinguallist={index_mode},'
               f'printmode={profile.print_mode},{chapter_start}')
    if profile.is_graduate:
        options += ',graduateformat'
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
             r'\renewcommand{\normalsize}{\cqunormallinespacing}', r'\setstretch{1.0}']
    if profile.is_thesis and not profile.is_graduate:
        lines += [r'\AtEndPreamble{\setmainfont{Times New Roman}\setsansfont{Times New Roman}}']
    if profile.is_graduate and profile.cover_blank_backs is not None:
        setting = 'true' if profile.cover_blank_backs else 'false'
        lines += [rf'\cqucoverblankbacks{setting}']
    lines += [r'\begin{document}', r'\normalsize', r'\input{contents/cover-info}',
              r'\input{contents/frontmatter_setup}']
    if profile.is_thesis:
        lines += [r'\hypersetup{pageanchor=false}']
        lines += title_pages_source(profile).strip().splitlines()
    lines += [r'\frontmatter']
    if profile.is_thesis:
        lines += [r'\hypersetup{pageanchor=true}']
    lines += [r'\makeabstract']
    if not profile.is_graduate:
        lines += [r'\setlength{\cftbeforetoctitleskip}{0pt}',
                  r'\setlength{\cftaftertoctitleskip}{20pt}']
    lines += [r'\tableofcontents',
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
    if profile.is_graduate:
        lines += [r'\cquFinishMainChapters']
    if not profile.is_thesis:
        lines += [r'\backmatter']
    lines += [r'\IfFileExists{ref/refs.bib}{%',
              rf'  \bibliographystyle{{{profile.bibliography_style}}}%',
              r'  \bibliography{ref/refs}%', '}{}',
              r'\input{contents/backmatter_setup}', r'\end{document}']
    return '\n'.join(lines) + '\n'


def make_project(root: Path, profile: PaperProfile, title_tex: str = '',
                 chapter_numbers: tuple[int, ...] = (), *, replace: bool = False) -> Path:
    if profile.submission == 'archive':
        cover, _, declaration = selected_pages(profile)
        missing = [name for name in (cover, declaration) if not (root / 'input' / name).is_file()]
        if missing:
            raise FileNotFoundError('请将学校封面和已签署声明放入 input/，缺少 ' + '、'.join(missing))
    dataset = source_for(root / 'input', profile.blind_review)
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
                                              'README_THESIS_COMPONENTS.md', 'README_SUBFIGURE_GRID_TEMPLATE.md',
                                              'README_EQUATION_SPACING.md', 'README_ENUM_LABEL_SPACING_UPDATE.md', 'README_FLOAT_LAYOUT.md', 'layout-policy.yaml', 'README_TABLE_TEMPLATE.md'}):
            shutil.copy2(src, project)
    shutil.copy2(root / 'runtime/ctexopts.cfg', project)
    if profile.is_thesis:
        shutil.copy2(template / 'figures/CQUbadge.pdf', project / 'figures')
    if profile.is_graduate:
        shutil.copy2(template / 'figures/CQU-cover-seal.pdf', project / 'figures')
    for name in (*COMPONENTS, *selected_pages(profile)):
        if profile.blind_review and name in REVIEW_OMISSIONS:
            continue
        if name == 'dataset.tex':
            if dataset:
                (project / 'contents' / name).write_text(dataset, encoding='utf-8')
            continue
        supplied = root / 'input' / name
        if supplied.is_file():
            shutil.copy2(supplied, project / 'contents')
    shutil.copytree(template / 'examples/components', project / 'examples/components')
    (project / 'tools').mkdir()
    shutil.copy2(root / 'scripts/sort_abbreviations.py', project / 'tools')
    shutil.copy2(root / 'scripts/table_layout.py', project / 'tools')
    shutil.copy2(root / 'scripts/float_layout.py', project / 'tools')
    shutil.copy2(root / 'scripts/layout_search.py', project / 'tools')
    shutil.copy2(root / 'scripts/linked_layout.py', project / 'tools')

    refs = root / 'input/references.bib'
    if refs.is_file():
        shutil.copy2(refs, project / 'ref/refs.bib')
    (project / 'main.tex').write_text(main_source(profile, chapter_numbers), encoding='utf-8')
    cover = (template / 'contents/cover-info.tex').read_text(encoding='utf-8')
    cover = cover.replace('中文论文题名待填写', title_tex) if title_tex else cover
    (project / 'contents/cover-info.tex').write_text(cover, encoding='utf-8')
    shutil.copy2(template / 'contents/frontmatter-blank.tex', project / 'contents/frontmatter_setup.tex')
    shutil.copy2(template / 'contents/backmatter_setup.tex', project / 'contents')
    if profile.is_thesis:
        shutil.copy2(template / 'contents/declaration-public-draft.tex', project / 'contents')
    return project
