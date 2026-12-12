%%
%% This is file `cquthesis.cls',
%% generated with the docstrip utility.
%%
%% The original source files were:
%%
%% cquthesis.dtx  (with options: `cls')
%% 
%% This is a generated file.
%% 
%% Copyright (C) 2016-2022 by Zhennan Li <i@nanmu.me>
%% This file may be distributed and/or modified under the
%% conditions of the LaTeX Project Public License, either
%% version 1.3 of this license or (at your option) any later
%% version. The latest version of this license is in:
%% 
%% http://www.latex-project.org/lppl.txt
%% 
%% and version 1.3 or later is part of all distributions of
%% LaTeX version 2005/12/01 or later.
%% 
\NeedsTeXFormat{LaTeX2e}[1999/12/01]
\ProvidesClass{cquthesis}
[2019/10/12 v1.40 Chongqing University Thesis Template]
\hyphenation{Cqu-Thesis}
\newcommand{\cquthesis}{\textsc{CquThesis}}
\def\version{1.30}
\RequirePackage{kvoptions}
\SetupKeyvalOptions{
family=cqu,
prefix=cqu@,
setkeys=\kvsetkeys}
\newif\ifcqu@bachelor
\newif\ifcqu@master
\newif\ifcqu@doctor
\cqu@bachelorfalse\cqu@masterfalse\cqu@doctorfalse
\define@key{cqu}{type}{%
\expandafter\csname cqu@#1true\endcsname}
\DeclareBoolOption{liberalformat}
\DeclareBoolOption[true]{academic}
\DeclareComplementaryOption{proffesionalmaster}{academic}
\DeclareBoolOption[false]{openany}
\DeclareComplementaryOption{openright}{openany}
\DeclareBoolOption[true]{blankleft}
\DeclareBoolOption[false]{abstractopenright}
\DeclareBoolOption[false]{blindtrail}
\DeclareBoolOption[false]{graduateformat}
\newif\if@onesideprint
\newif\if@twosideprint
\newif\if@autoprint
\@onesideprintfalse\@twosideprintfalse\@autoprintfalse
\define@key{cqu}{printmode}{%
\expandafter\csname @#1printtrue\endcsname}
\DeclareBoolOption[false]{secret}
\DeclareBoolOption[false]{seriftoc}
\DeclareBoolOption{continuoustoc}
\newif\if@bioff
\newif\if@bicombined
\newif\if@biapart
\@biofffalse\@bicombinedfalse\@biapartfalse
\define@key{cqu}{bilinguallist}{%
\@biofffalse\@bicombinedfalse\@biapartfalse
\expandafter\csname @bi#1true\endcsname}
\DeclareDefaultOption{\PassOptionsToClass{\CurrentOption}{ctexbook}}
\kvsetkeys{cqu}{}
\ProcessKeyvalOptions*
\PassOptionsToPackage{no-math}{fontspec}
\ifcqu@openany
\LoadClass[openany,a4paper,oneside,UTF8,zihao=-4,scheme=plain,linespread=1.39,space=auto]{ctexbook}
\else
\LoadClass[openright,a4paper,oneside,UTF8,zihao=-4,scheme=plain,linespread=1.39,space=auto]{ctexbook}
\fi
\ifcqu@bachelor\relax\else
\ifcqu@master\relax\else
\ifcqu@doctor\relax\else
\ClassError{cquthesis}%
{Specified thesis type is obligatory: \MessageBreak
type=[bachelor|master|doctor]}{}
\fi
\fi
\fi
\if@autoprint\relax\else
\if@onesideprint\relax\else
\if@twosideprint\relax\else
\ClassWarning{cquthesis}%
{Unexpected or missing print mode, processing with AUTO: \MessageBreak
printmode=[oneside|twoside|auto]}{}
\@autoprinttrue
\fi
\fi
\fi
\if@bioff\relax\else
\if@bicombined\relax\else
\if@biapart\relax\else
\kvsetkeys{cqu}{bilinguallist=off,}
\ClassWarning{cquthesis}%
{Unexpected or missing bilingual list mode, processing with OFF: \MessageBreak
bilinguallist=[off|combined|apart]}{}
\fi
\fi
\fi
\RequirePackage{etoolbox}
\RequirePackage{xparse}
\RequirePackage{environ}
\RequirePackage{calc}
\RequirePackage{ifxetex}
\RequirePackage{fontspec}
\RequirePackage{amsmath}
\RequirePackage{amssymb}
\RequirePackage{amsfonts}
\RequirePackage[defaultsups]{newtxtext}
\RequirePackage{pifont}
\RequirePackage{xeCJKfntef}
\RequirePackage{newfloat}
\RequirePackage{caption}
\RequirePackage[labelformat=simple]{subcaption}
\RequirePackage{bicaption}
\RequirePackage{array}
\RequirePackage{tabularx}
\RequirePackage{booktabs}
\RequirePackage{longtable}
\RequirePackage{multirow}
\RequirePackage{diagbox}
\RequirePackage{tabu}
\RequirePackage{courier}
\RequirePackage{graphicx}
\RequirePackage{pdfpages}
\RequirePackage[shortlabels,inline]{enumitem}
\RequirePackage[amsmath,thmmarks,hyperref]{ntheorem}
\RequirePackage{changepage}
\RequirePackage{afterpage}
\RequirePackage[bottom,perpage,hang,symbol*]{footmisc}
\raggedbottom
\RequirePackage{varwidth}
\RequirePackage{xcolor}
\RequirePackage{metalogo}
\RequirePackage{xspace}
\RequirePackage[numbers,square,comma,super,sort&compress]{natbib}
\patchcmd{\@chapter}{\addtocontents{lof}{\protect\addvspace{10\p@}}}{}{}{} % lof
\patchcmd{\@chapter}{\addtocontents{lot}{\protect\addvspace{10\p@}}}{}{}{} % lot
% Load titlesec first: hyperref then defers section anchors until after
% the page break chosen for the actual heading (including subsections).
\ifcqu@graduateformat\RequirePackage{titlesec}\fi
\RequirePackage[hyperfootnotes=false,]{hyperref}
\hypersetup{%
linktoc=all,
bookmarksnumbered=true,
bookmarksopen=true,
bookmarksopenlevel=1,
breaklinks=true,
colorlinks=false,
plainpages=false, 
pdfborder=0 0 0}
\urlstyle{same}
\ifxetex
\def\CJK@null{\kern\CJKnullspace\Unicode{48}{7}\kern\CJKnullspace}
\defaultfontfeatures{Mapping=tex-text}
\fi
\RequirePackage{tocloft}
\ifxetex
\hypersetup{%
CJKbookmarks=true}
\else
\hypersetup{%
unicode=true,
CJKbookmarks=false}
\fi
\newcount\cqu@printblankpages
\newcount\cqu@printprefixpages
\newcount\cqu@printprefixblanks
\newcommand{\cqu@printblankpage}{%
  \global\advance\cqu@printblankpages\@ne
  \ifcqu@blankleft\thispagestyle{style@empty}\fi
  \null\clearpage}
\renewcommand{\cleardoublepage}{%
\clearpage
\if@twoside
  \ifodd\ReadonlyShipoutCounter
    \cqu@printblankpage
  \fi
\fi
}%\cleardoublepage
\newcommand{\cquRegisterFrontPrintPages}[4]{%
  \csdef{cqu@frontpages@#1}{%
    \if@twoside
      \global\advance\cqu@printblankpages by #4\relax
      \includepdf[pages={#3},pagecommand={\thispagestyle{empty}}]{#1}%
    \else
      \includepdf[pages={#2},pagecommand={\thispagestyle{empty}}]{#1}%
    \fi}}
\newcommand{\cquIncludePrintFrontPDF}[1]{%
  \cleardoublepage
  \ifcsdef{cqu@frontpages@#1}{\csuse{cqu@frontpages@#1}}%
    {\includepdf[pages=-,pagecommand={\thispagestyle{empty}}]{#1}}}
\InputIfFileExists{cqu-front-pages.tex}{}{}
\newcommand\cqu@addblankpage{%
\afterpage{%
{\null\ifcqu@blankleft\pagestyle{style@empty}\fi\clearpage}}}
\newif\if@backmatter
\renewcommand{\frontmatter}{%
\@backmatterfalse
\cleardoublepage
\ifcqu@graduateformat
  \global\cqu@printprefixpages=\ReadonlyShipoutCounter
  \global\cqu@printprefixblanks=\cqu@printblankpages
\fi
\@openrightfalse
\pagenumbering{Roman}
\pagestyle{style@normal}
\ctexset{chapter/numbering = false,}
}
\renewcommand{\mainmatter}{%
\@backmatterfalse
\cleardoublepage
\ifcqu@openany\@openrightfalse\else\@openrighttrue\fi
\pagenumbering{arabic}
\pagestyle{style@normal}
\ctexset{chapter/numbering = true,}
}
\renewcommand{\backmatter}{%
\@backmattertrue
\cleardoublepage
\ctexset{chapter/numbering = false,
section/number  = \Alph{section},
section/name  = {,.},
subsection/number = \CTEXthesection{}\arabic{subsection},}%
\setcounter{chapter}{0} 
}
\RequirePackage{geometry}
\geometry{
a4paper, ignoreall, nomarginpar,
inner=25mm, outer=25mm, top=30mm, bottom=28mm,
bindingoffset=10mm, head=16mm, headsep=11mm, foot=12mm, footnotesep=5mm}
\ifcqu@graduateformat
  % Page-number baseline is 15 mm from the paper edge.
  \geometry{bottom=25mm,footskip=10mm}
\fi
% Count shipped pages across numbering resets. Exclude blank backs added
% by the class so a duplex run does not increase its own print threshold.
\if@autoprint
  \newread\cqu@printread
  \newwrite\cqu@printwrite
  \def\cqu@printpages{0}%
  \openin\cqu@printread=\jobname.cquprint\relax
  \ifeof\cqu@printread\else
    \read\cqu@printread to \cqu@printpages
  \fi
  \closein\cqu@printread
  \ifnum\cqu@printpages>70 \@twosideprinttrue\else\@onesideprinttrue\fi
  \AddToHook{enddocument/afterlastpage}{%
    \edef\cqu@printpages{\number\numexpr
      \ReadonlyShipoutCounter-\cqu@printblankpages
        -\cqu@printprefixpages+\cqu@printprefixblanks\relax}%
    \immediate\openout\cqu@printwrite=\jobname.cquprint\relax
    \immediate\write\cqu@printwrite{\cqu@printpages}%
    \immediate\closeout\cqu@printwrite
    \ifnum\cqu@printpages>70
      \if@onesideprint\ClassWarningNoLine{cquthesis}{CQU print layout requires a rerun}\fi
    \else
      \if@twosideprint\ClassWarningNoLine{cquthesis}{CQU print layout requires a rerun}\fi
    \fi}%
\fi
\if@onesideprint
\ClassWarning{cquthesis}{Printing under oneside mode.}{}
\else
\if@twosideprint
\geometry{twoside}
\ClassWarning{cquthesis}{Printing under twoside mode.}{}
\fi
\fi
\RequirePackage{fancyhdr}
% Degree labels come from cquthesis.cfg; course-paper mode can select its own label.
\newcommand{\cqu@runningdegree}{\zihao{5}\songti\cqu@thesisname}
\fancypagestyle{style@empty}{%
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}}
\fancypagestyle{style@fixhead}{%
\fancyhead{}
\fancyhead[EC]{\cqu@runningdegree}
\fancyhead[OC]{\zihao{5}\songti\leftmark}
\fancyfoot{}
\fancyfoot[C]{\rmfamily\zihao{-5}\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0pt}}
\fancypagestyle{style@normal}{%  修改页眉样式
\fancyhf{} % 清空页眉页脚
\fancyhead[L]{\cqu@runningdegree}
\fancyhead[R]{\zihao{5}\songti\leftmark} % E: 偶数页。 // 页眉2023版本
\fancyfoot{}
\fancyfoot[C]{\rmfamily\zihao{-5}\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0pt}}
\newcommand{\cqu@fixhead}{%
\ifcqu@graduateformat
  \thispagestyle{style@normal}%
\else
\if@twosideprint %仅双页打印需要修正
\checkoddpage
\ifoddpage\relax\else
\thispagestyle{style@fixhead}
\fi
\fi
\fi
}%\cqu@fixhead
\AtBeginDocument{%
\pagestyle{style@empty}
\renewcommand{\chaptermark}[1]{%
\ifnum\value{chapter}>0%
\@mkboth{\CTEXthechapter\hskip\ccwd#1}{}%
\else
\@mkboth{#1}{}%
\fi}}%\chaptermark
\let\@afterindentfalse\@afterindenttrue
\@afterindenttrue
\setlength{\parskip}{0pt}
\ctexset{%
punct=quanjiao,
autoindent=true,
space=auto}
\setlist{
nosep,
itemjoin = {{；}}
}%setlist
\def\@circlenum#1{%
\ifnum \value{#1} >10
\ClassError{cquthesis}%
{More than 10 subsubsections in a subsection cannot be handled.}{}
\fi
\ding{\the\numexpr\value{#1}+171\relax}%
}
\def\footnoterule{\vskip-3\p@\hrule\@width0.3\textwidth\@height0.4\p@\vskip2.6\p@}
\let\cqu@footnotesize\footnotesize
\renewcommand{\footnotesize}{\cqu@footnotesize\zihao{-5}}
\footnotemargin1.5em\relax
\let\cqu@makefnmark\@makefnmark
\def\cqu@@makefnmark{\mbox{{\normalfont\@thefnmark}}}
\pretocmd{\@makefntext}{\let\@makefnmark\cqu@@makefnmark}{}{}
\apptocmd{\@makefntext}{\let\@makefnmark\cqu@makefnmark}{}{}
\allowdisplaybreaks[4]
\let\cqu@tagform@\tagform@
\renewcommand{\eqref}[1]{\cqueqshortname\textup{(\ref{#1})}}
\theorembodyfont{\rmfamily\songti}
\theoremheaderfont{\rmfamily\heiti}
\RequirePackage[version=4]{mhchem}
\AtBeginDocument{\pretocmd{\ce}{{ }}{}{}}
\newcommand{\cec}[1]{\cesplit{{\,\ }{\0}}{#1}}
\RequirePackage{siunitx}
\RequirePackage{upgreek}
\ifxetex
\sisetup{%
math-micro = {\upmu},
text-micro = {\textmu},
}%\sisetup
\fi
\setlength{\floatsep}{20bp plus2bp minus2bp}
\setlength{\intextsep}{20bp plus2bp minus2bp}
\setlength{\textfloatsep}{20bp plus2bp minus2bp}
\setlength{\@fptop}{6bp plus2bp}
\setlength{\@fpsep}{12bp plus2bp}
\setlength{\@fpbot}{6bp plus2bp}
\renewcommand{\textfraction}{0.15}
\renewcommand{\topfraction}{0.85}
\renewcommand{\bottomfraction}{0.65}
\renewcommand{\floatpagefraction}{0.60}
\AtBeginDocument{%
\renewcommand{\thefigure}{%
\if@backmatter
\CTEXthesection \@arabic \c@figure
\else
\ifnum \c@chapter >\z@ \thechapter .\fi \@arabic \c@figure
\fi}
\renewcommand{\thetable}{%
\if@backmatter
\CTEXthesection \@arabic \c@table
\else
\ifnum \c@chapter >\z@ \thechapter .\fi \@arabic \c@table
\fi}
\renewcommand{\theequation}{%
\if@backmatter
\CTEXthesection \@arabic \c@equation
\else
\ifnum \c@chapter >\z@ \thechapter .\fi \@arabic \c@equation
\fi}
}
\def\cqu@tabular{\zihao{5}\@tabular}
\DeclareCaptionLabelFormat{cqu}{{\zihao{5}\rmfamily\songti #1~#2}}
\DeclareCaptionLabelSeparator{cqu}{\hspace{0.5\ccwd}}
\DeclareCaptionFont{cqu}{\zihao{5}\rmfamily\songti}
\captionsetup{justification=centerlast}
\captionsetup{labelformat=cqu,labelsep=cqu,font=cqu}
\captionsetup[table]{position=top,belowskip=6bp,aboveskip=0bp}
\captionsetup[figure]{position=bottom,belowskip=0bp,aboveskip=6bp}
\captionsetup[sub]{font=cqu,skip=6bp}
\renewcommand{\thesubfigure}{(\alph{subfigure})}
\renewcommand{\thesubtable}{(\alph{subtable})}
\DeclareCaptionOption{bi-first}[]{%
\def\tablename{\shorttablename}
\def\figurename{\shortfigurename}
}%bi-first
\DeclareCaptionOption{bi-second}[]{%
\def\tablename{\shorttablenameEN}
\def\figurename{\shortfigurenameEN}
}%bi-second
\captionsetup[bi-first]{bi-first}
\captionsetup[bi-second]{bi-second}
\DeclareFloatingEnvironment[fileext=lofEN]{figuresEN}[\shortfigurenameEN][\listoffiguresnameEN]
\DeclareFloatingEnvironment[fileext=lotEN]{tablesEN}[\shorttablenameEN][\listoftablesnameEN]
\if@bioff
  \captionsetup[bi-second]{list=false}
\else
  \if@biapart\captionsetup[bi-second]{listtype+=sEN}\fi
\fi
\if@biapart\relax
\else
\AtBeginDocument{%
\let\listoffiguresEN\relax
\let\listoftablesEN\relax
\let\listofequationsEN\relax
}%AtBeginDocument
\fi
\AtBeginEnvironment{tabularx}{\begingroup\ifcqu@graduateformat\else\zihao{5}\fi}
\AtEndEnvironment{tabularx}{\endgroup}
\setlength{\tabcolsep}{12pt}
\renewcommand{\tabularxcolumn}[1]{m{#1}}
\newcommand{\bigcell}[1]{\vspace{6pt}\begin{varwidth}{\linewidth}#1\end{varwidth}\vspace{6pt}}
\newcommand{\headcell}[1]{\multicolumn{1}{c}{\heiti #1}}
\newcommand{\colsep}[1][12pt]{\setlength{\tabcolsep}{#1}}
\setlength{\LTpre}{\bigskipamount}
\setlength{\LTpost}{\bigskipamount}
\let\cqu@LT@array\LT@array
\def\LT@array{\zihao{5}\cqu@LT@array}
\RequirePackage{listings}
\lstdefinestyle{lstStyleBase}{%
basicstyle=\footnotesize\ttfamily,
aboveskip=\medskipamount,
belowskip=\medskipamount,
lineskip=0pt,
boxpos=c,
showlines=false,
extendedchars=true,
upquote=true,
tabsize=2,
showtabs=false,
showspaces=false,
showstringspaces=false,
numbers=left,
numberstyle=\tiny,
linewidth=\linewidth,
xleftmargin=4pt,
xrightmargin=0pt,
resetmargins=false,
breaklines=true,
breakatwhitespace=false,
breakindent=0pt,
breakautoindent=true,
columns=flexible,
keepspaces=true,
framesep=3pt,
rulesep=2pt,
framerule=1pt,
backgroundcolor=\color{gray!5},
stringstyle=\color{green!40!black!100},
keywordstyle=\bfseries\color{blue!50!black},
commentstyle=\slshape\color{black!60}}
\lstdefinestyle{lstStyleCplus}{%
style=lstStyleBase,
frame=l,
rulecolor=\color{blue},
language=C++}
\lstdefinestyle{lstStylePython}{%
style=lstStyleBase,
frame=l,
rulecolor=\color{cyan},
language=Python}
\lstnewenvironment{C++}{\lstset{style=lstStyleCplus}}{}
\lstnewenvironment{Cplus}{\lstset{style=lstStyleCplus}}{}
\lstnewenvironment{Python}{\lstset{style=lstStylePython}}{}
\newcounter{cquXuHao}
\newcounter{cquXuHaoType}
\setcounter{cquXuHaoType}{1}
\newcommand{\xuhaoseparator}{}
\newcommand{\xuhaotype}[1][1]{
\ifnum #1>6 \ClassError{cquthesis}%
{Available choices from 1-6.}{}%
\fi
\setcounter{cquXuHaoType}{#1}
}%\xuhaotype
\newcommand{\output@xuhao}{%
\ifcase\value{cquXuHaoType}
\or \arabic{cquXuHao} %1
\or \Alph{cquXuHao} %2
\or \alph{cquXuHao} %3
\or \Roman{cquXuHao} %4
\or \roman{cquXuHao} %5
\or \ifnum\value{cquXuHao}>9\ClassError{cquthesis}%
{Xuhao(rownum) of type-6 must be under 10.}{}%
\else\fnsymbol{cquXuHao}
\fi %6
\fi
}%\output@xuhao
\newcommand{\xuhao}[1][0]{
\ifcase #1
\stepcounter{cquXuHao} %0
\output@xuhao\xuhaoseparator\xspace
\or \resetxuhao\stepcounter{cquXuHao} %1
\output@xuhao\xuhaoseparator\xspace
\fi
}%\xuhao
\newcommand{\resetxuhao}{\setcounter{cquXuHao}{0}}
\let\rownum\xuhao
\let\resetrownum\resetxuhao
\let\rownumtype\xuhaotype
\let\setxuhao\xuhaotype
\let\rownumseparator\xuhaoseparator
\newcommand{\secretize}[1]{%
\ifcqu@blindtrail
{***}
\else
{#1}
\fi
}
\newcommand{\cqu@@secretizeenv}[1]{\long\gdef\cqu@secretizeenv{#1}}
\newenvironment{secretizeEnv}{\Collect@Body\cqu@@secretizeenv}{%
\ifcqu@blindtrail
\relax
\else
\cqu@secretizeenv
\fi
}
\def\cqu@def@term #1{%
\define@key{cqu}{#1}{\csname #1\endcsname{##1}}
\expandafter\gdef\csname #1\endcsname##1{%
\expandafter\gdef\csname cqu@#1\endcsname{##1}}
\csname #1\endcsname{}}
\cqu@def@term{ctitle}
\cqu@def@term{etitle}
\cqu@def@term{cauthor}
\cqu@def@term{eauthor}
\cqu@def@term{studentid}
\cqu@def@term{csupervisor}
\cqu@def@term{esupervisor}
\cqu@def@term{cassistsupervisor}
\cqu@def@term{cextrasupervisor}
\cqu@def@term{eassistsupervisor}
\cqu@def@term{eextrasupervisor}
\cqu@def@term{cpsupervisor}
\cqu@def@term{epsupervisor}
\cqu@def@term{ccosupervisor}
\cqu@def@term{ecosupervisor}
\cqu@def@term{cmajor}
\cqu@def@term{cmajora}
\cqu@def@term{cmajorb}
\cqu@def@term{cmajorc}
\cqu@def@term{emajor}
\cqu@def@term{cclass}
\cqu@def@term{research_direction}
\cqu@def@term{edgree}
\cqu@def@term{cdepartment}
\cqu@def@term{edepartment}
\cqu@def@term{mycdate}
\cqu@def@term{myedate}
\cqu@def@term{cdegreecategory}
\cqu@def@term{edegreecategory}
\cqu@def@term{edegree}
\cqu@def@term{cresearchdirection}
\cqu@def@term{eresearchdirection}
\cqu@def@term{cchair}
\cqu@def@term{echair}
\cqu@def@term{emastertrack}
\cqu@def@term{cengineeringfield}
\cqu@def@term{eengineeringfield}
\cqu@def@term{csupervisorrole}
\cqu@def@term{esupervisorrole}
\def\cqu@parse@keywords#1{
\define@key{cqu}{#1}{\csname #1\endcsname{##1}}
\expandafter\gdef\csname cqu@#1\endcsname{}
\expandafter\gdef\csname #1\endcsname##1{
\@for\reserved@a:=##1\do{
\expandafter\ifx\csname cqu@#1\endcsname\@empty\else
\expandafter\g@addto@macro\csname cqu@#1\endcsname{%
\ignorespaces\csname cqu@#1@separator\endcsname}
\fi
\expandafter\expandafter\expandafter\g@addto@macro%
\expandafter\csname cqu@#1\expandafter\endcsname\expandafter{\reserved@a}}}}
\cqu@parse@keywords{ckeywords}
\cqu@parse@keywords{ekeywords}
\def\cqusetup{\kvsetkeys{cqu}}
% The reference PDF uses a separate title-page layout for graduate theses.
\RequirePackage{cqu-graduate-cover}
\newcommand{\cqu@coverfield}[2]{#1 & #2\\}
\newcommand{\cqu@degreecategoryCN}{%
  \ifcqu@academic（学术学位）\else（专业学位）\fi}
\newcommand{\cqu@undergraduatecoverCN}{%
  \thispagestyle{style@empty}%
  \begin{center}
    \null\vfill
    \rmfamily\heiti
    {\zihao{-2}\cqu@thesistypenameCN\par}\vfill
    {\zihao{2}\cqu@ctitle\par}\vfill
    \includegraphics[width=6cm]{CQUbadge.pdf}\par
    \vfill
    \begingroup
    \zihao{3}%
    \begin{tabular}{@{}l@{\hspace{.5\ccwd}}>{\raggedright\arraybackslash}p{.56\textwidth}@{}}
      \cqu@coverfield{\cqu@studentCN：}{\cqu@cauthor}
      \cqu@coverfield{学号：}{\cqu@studentid}
      \cqu@coverfield{指导教师：}{\cqu@csupervisor}
      \ifdefempty{\cqu@cassistsupervisor}{}{\cqu@coverfield{助理指导教师：}{\cqu@cassistsupervisor}}
      \ifdefempty{\cqu@cextrasupervisor}{}{\cqu@coverfield{校外指导教师：}{\cqu@cextrasupervisor}}
      \cqu@coverfield{专业：}{\cqu@cmajor}
      \cqu@coverfield{日期：}{\cqu@mycdate}
    \end{tabular}\par
    \endgroup
    \vfill\null
  \end{center}}
\newcommand{\cqu@undergraduatecoverEN}{%
  \clearpage
  \thispagestyle{style@empty}%
  \begin{center}
    \null\vfill
    \rmfamily
    {\zihao{-2}\cqu@thesistypenameEN\par}\vfill
    {\zihao{-1}\textbf{\cqu@etitle}\par}\vfill
    \includegraphics[width=5cm]{CQUbadge.pdf}\par
    \vfill
    {\fontsize{14bp}{27bp}\selectfont
    \begin{tabular}{@{}l@{\hspace{.5em}}>{\raggedright\arraybackslash}p{.51\textwidth}@{}}
      \cqu@coverfield{Author:}{\textbf{\cqu@eauthor}}
      \cqu@coverfield{Student number:}{\cqu@studentid}
      \cqu@coverfield{Supervisor:}{\cqu@esupervisor}
      \ifdefempty{\cqu@eassistsupervisor}{}{\cqu@coverfield{Assistant supervisor:}{\cqu@eassistsupervisor}}
      \ifdefempty{\cqu@eextrasupervisor}{}{\cqu@coverfield{External supervisor:}{\cqu@eextrasupervisor}}
      \cqu@coverfield{Major:}{\cqu@emajor}
      \cqu@coverfield{Date:}{\cqu@myedate}
    \end{tabular}\par}
    \vfill\null
  \end{center}}
\def\makecover{%
\begingroup
\ifcqu@blindtrail
  \def\cqu@cauthor{***}\def\cqu@eauthor{***}\def\cqu@studentid{***}%
  \def\cqu@csupervisor{***}\def\cqu@esupervisor{***}%
  \def\cqu@cchair{***}\def\cqu@echair{***}%
  \let\cqu@cassistsupervisor\@empty\let\cqu@eassistsupervisor\@empty
  \let\cqu@cextrasupervisor\@empty\let\cqu@eextrasupervisor\@empty
  \let\cqu@cpsupervisor\@empty\let\cqu@epsupervisor\@empty
  \let\cqu@ccosupervisor\@empty\let\cqu@ecosupervisor\@empty
\fi
\hypersetup{%
pdftitle = {\cqu@ctitle},
pdfauthor = {\cqu@cauthor},
pdfsubject = {\cqu@thesistypenameCN},
pdfkeywords = {\cqu@ckeywords},
pdfcreator = {CQUThesis--v\version, a LaTeX template.}
}
\cleardoublepage
\phantomsection
\pdfbookmark[-1]{\cqu@ctitle}{ctitle}
\ifcqu@bachelor
  \cqu@undergraduatecoverCN
  \cleardoublepage
  \cqu@undergraduatecoverEN
\else
  \cqu@graduatecoverCN
  \cleardoublepage
  \cqu@graduatecoverEN
\fi
\endgroup
}%makecover
\newcommand{\cqu@@cabstract}[1]{\long\gdef\cqu@cabstract{#1}}
\newenvironment{cabstract}{\Collect@Body\cqu@@cabstract}{}
\newcommand{\cqu@@eabstract}[1]{\long\gdef\cqu@eabstract{#1}}
\newenvironment{eabstract}{\Collect@Body\cqu@@eabstract}{}
\def\makeabstract{%
\cleardoublepage
\normalsize
\cqu@makeabstract
}%makeabstract
\newcommand{\cqu@makeabstract}{%
\clearpage
\chapter[\cqu@cabstract@tocname]{\cqu@cabstract@name}
\pagestyle{style@normal}
%\cqu@fixhead
\pagenumbering{Roman}
\cqu@cabstract
\vskip12bp
\cqu@put@kw{{\heiti\cqu@ckw@title\cqu@title@separatorCN}}{\cqu@ckeywords}
}
\newbox\cqu@kw
\newcommand{\cqu@put@kw}[2]{%
\begingroup
\setbox\cqu@kw=\hbox{#1}
\noindent\hangindent\wd\cqu@kw\hangafter1
\box\cqu@kw#2\par
\endgroup}
\NewDocumentCommand{\cqu@makeauth}{o}{%
\ifcqu@blindtrail
  \ClassWarningNoLine{cquthesis}{Declaration omitted for blind review}%
\else
  \IfNoValueTF{#1}{%
    \ifcqu@secret
      \ClassError{cquthesis}{Public declaration unavailable in secret mode}{Supply the approved declaration PDF.}%
    \else
      \input{contents/declaration-public-draft}%
    \fi
  }{\cquIncludePrintFrontPDF{#1}}%
\fi
}%\cqu@makeauth
\let\cquauthpage\cqu@makeauth
\newlist{cqu@denotation}{description}{1}
\setlist[cqu@denotation]{%
nosep,
font = \normalfont,
align = left,
leftmargin = !,
labelindent = 0mm,
labelwidth = 25mm,
labelsep* = 5mm,
itemindent = 0mm,
}%\setlist
\newcommand{\cqu@symboltableheading}[1]{\chapter*{\heiti#1}}
\newcommand{\cqu@symboltablefont}{\zihao{5}}
\NewDocumentEnvironment{denotation}{O{0mm} O{15mm}}{%
\cqu@symboltableheading{\cqu@denotation@name}
\chaptermark{\cqu@denotation@name}\cqu@fixhead
\cqu@symboltablefont\begin{cqu@denotation}[labelindent = #1,labelwidth=#2,]
}{
\end{cqu@denotation}}%\denotation
\newlist{cqu@abbreviate}{description}{1}
\setlist[cqu@abbreviate]{%
nosep,
font = \normalfont,
align = left,
leftmargin = !,
labelindent = 0mm,
labelwidth = 25mm,
labelsep* = 5mm,
itemindent = 0mm,
}%\setlist
\NewDocumentEnvironment{abbreviate}{O{0mm} O{15mm}}{%
\cqu@symboltableheading{\cqu@abbreviate@name}
\chaptermark{\cqu@abbreviate@name}\cqu@fixhead
\cqu@symboltablefont\begin{cqu@abbreviate}[labelindent = #1,labelwidth=#2,]
}{
\end{cqu@abbreviate}}%\abbreviate
\setcounter{tocdepth}{2}
\setcounter{secnumdepth}{3}
\setlength{\cftbeforechapskip}{1mm}
\ifcqu@liberalformat
\cftsetindents{chapter}{0em}{1.5em}
\cftsetindents{section}{1.9em}{0.9em}
\cftsetindents{subsection}{4.0em}{1.5em}
\else
\cftsetindents{chapter}{0em}{1.5em}
\cftsetindents{section}{1.5em}{2.2em}
\cftsetindents{subsection}{3.7em}{2.9em}
\fi
\ifcqu@seriftoc
\renewcommand{\cftchapleader}{\cftdotfill{\cftdotsep}}
\renewcommand{\cftchapfont}{\zihao{4}\sffamily\heiti}
\renewcommand{\cftsecfont}{\zihao{5}\sffamily\heiti}
\renewcommand{\cftsubsecfont}{\zihao{5}}
\fi
\newlistof[chapter]{equations}{equ}{\listofequationsname}
\newlistof[chapter]{equationsEN}{equEN}{\listofequationsnameEN}
\DeclareDocumentCommand{\listeq}{ m o }{%
\addcontentsline{equ}{equations}{\protect\numberline{\theequation}#1}\par
\IfNoValueTF{#2}{%
\relax
}{%
\if@bicombined
\addcontentsline{equ}{equations}{\protect\numberline{\theequation}#2}\par
\else
\if@biapart
\addcontentsline{equEN}{equationsEN}{\protect\numberline{\theequation}#2}\par
\fi
\fi
}
}%listeq
\setlength{\cftequationsnumwidth}{2.5em}
\setlength{\cftequationsENnumwidth}{2.5em}
\let\eqlist\listeq
\tocloftpagestyle{style@normal}
\renewcommand{\cfttoctitlefont}{%
\phantomsection\pdfbookmark[0]{\cqu@tocnameinbkmark}{toc}\cqu@fixhead\hfill\bfseries\sffamily\heiti\zihao{3}}
\renewcommand{\cftloftitlefont}{\cqu@fixhead\hfill\sffamily\heiti\zihao{3}}
\renewcommand{\cftlottitlefont}{\cqu@fixhead\hfill\sffamily\heiti\zihao{3}}
\renewcommand{\cftequtitlefont}{\cqu@fixhead\hfill\sffamily\heiti\zihao{3}}
\renewcommand{\cftequENtitlefont}{\cqu@fixhead\hfill\sffamily\heiti\zihao{3}}
\renewcommand{\cftaftertoctitle}{\hfill}
\renewcommand{\cftafterloftitle}{\hfill}
\renewcommand{\cftafterlottitle}{\hfill}
\renewcommand{\cftafterequtitle}{\hfill}
\renewcommand{\cftafterequENtitle}{\hfill}
\renewcommand{\cftdot}{…}
\renewcommand{\cftdotsep}{0}
\renewcommand{\cftchapdotsep}{\cftdotsep}
\renewcommand{\cftchapleader}{\cftdotfill{\cftchapdotsep}}
\renewcommand{\cftsecleader}{\cftdotfill{\cftdotsep}}
\ifcqu@continuoustoc\relax\else
\renewcommand{\@cfttocstart}{\clearpage}
\renewcommand{\@cfttocfinish}{\clearpage}
\fi
\newcommand{\chapterstar}[1]{%
\chapter*{#1}%
\phantomsection
\@mkboth{#1}{}
\addcontentsline{toc}{chapter}{#1}}
\bibpunct{[}{]}{,}{s}{}{,}
\renewcommand\NAT@citesuper[3]{\ifNAT@swa%
\unskip\kern\p@\textsuperscript{\NAT@@open #1\NAT@@close}%
\if*#3*\else\ (#3)\fi\else #1\fi\endgroup}
\DeclareRobustCommand\inlinecite{\@inlinecite}
\def\@inlinecite#1{\begingroup\let\@cite\NAT@citenum\citep{#1}\endgroup}
\let\onlinecite\inlinecite
\AtBeginDocument{%
\pretocmd{\bibliography}{\begingroup\zihao{5}}{}{}
\apptocmd{\bibliography}{\endgroup}{}{}
}%AtBeginDocument
\renewcommand\@biblabel[1]{\zihao{5}[#1]}
\providecommand{\cqubibliographybaselineskip}{20pt}
\renewenvironment{thebibliography}[1]
{\chapterstar{\cqu@bib@name}%
% The bibliography uses the document baseline at its own font size.
\zihao{5}\fontsize{\f@size}{\cqubibliographybaselineskip}\selectfont
\list{\@biblabel{\@arabic\c@enumiv}}%
{\settowidth\labelwidth{\@biblabel{#1}}%
\leftmargin\labelwidth
\advance\leftmargin\labelsep
\setlength{\parsep}{0pt}
\setlength{\labelsep}{0.5em}
\setlength{\itemsep}{0pt}
\setlength{\listparindent}{0in}
\setlength{\itemindent}{0in}
\setlength{\rightmargin}{0in}
\@openbib@code
\usecounter{enumiv}%
\let\p@enumiv\@empty
\renewcommand\theenumiv{\@arabic\c@enumiv}}%
\sloppy
\clubpenalty4000
\@clubpenalty\clubpenalty
\widowpenalty4000%
\sfcode`\.\@m
}{%
\def\@noitemerr
{\@latex@warning{Empty `thebibliography' environment}}%
\endlist \vskip.2in}
\AtEndOfClass{\input{cquthesis.cfg}}
\endinput
%%
%% End of file `cquthesis.cls'.
