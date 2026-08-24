%%=====================================================================
%%  kaustacademy.cls — KAUST Academy Technical Report class
%%
%%  A modern, branded report template inspired by the technical-report
%%  style of leading AI labs, using the official KAUST / KAUST Academy
%%  color palette extracted from the logos:
%%      Navy   #133C6A   (primary)
%%      Teal   #00AAA7   (links & accents)
%%      Gold   #EBA900   |  Orange #E97404  |  Lime #AFBA0E  (facets)
%%      Gray   #72635A   (KAUST warm gray)
%%
%%  Class options:  10pt | 11pt (default) | 12pt, plus any article option.
%%=====================================================================
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{kaustacademy}[2026/07/12 v2.0 KAUST Academy Technical Report]

\def\ka@ptsize{11pt}
\DeclareOption{10pt}{\def\ka@ptsize{10pt}}
\DeclareOption{11pt}{\def\ka@ptsize{11pt}}
\DeclareOption{12pt}{\def\ka@ptsize{12pt}}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\LoadClass[a4paper,\ka@ptsize]{article}

%---------------------------- Base packages ---------------------------
\RequirePackage[english]{babel}
\RequirePackage[utf8]{inputenc}
\RequirePackage[T1]{fontenc}
\RequirePackage{etoolbox}
\RequirePackage{xcolor}
\RequirePackage{graphicx}
\RequirePackage{mathtools}          % loads amsmath (before newpxmath)
\RequirePackage{amssymb}

%------------------------------ Palette -------------------------------
\definecolor{kanavy}{HTML}{133C6A}    % primary brand navy
\definecolor{kateal}{HTML}{00AAA7}    % teal accent / links
\definecolor{kagold}{HTML}{EBA900}    % gold facet
\definecolor{kaorange}{HTML}{E97404}  % orange facet
\definecolor{kalime}{HTML}{AFBA0E}    % lime facet
\definecolor{kagray}{HTML}{72635A}    % KAUST warm gray
\definecolor{kaink}{HTML}{20262E}     % body ink
\colorlet{kahighlight}{kagold!28}     % \hl highlight tint

%----------------------------- Typography -----------------------------
% Body: Palatino family (newpx). Headings & display: Source Sans Pro.
\RequirePackage{newpxtext}
\RequirePackage{newpxmath}
\RequirePackage[scaled=0.98]{sourcesanspro}
\RequirePackage[scaled=0.92]{sourcecodepro}
\RequirePackage{microtype}
\linespread{1.06}

\newcommand{\katitlefont}{\rmfamily}


%------------------------------- Layout -------------------------------
\RequirePackage[a4paper,
  left=2.4cm, right=2.4cm, top=2.7cm, bottom=2.9cm,
  head=32pt, headsep=0.65cm, footskip=1.25cm]{geometry}

%--------------------------- Utility packages -------------------------
\RequirePackage[section]{placeins}
\RequirePackage{float}
\RequirePackage{siunitx}
\RequirePackage{booktabs}
\RequirePackage{longtable}
\RequirePackage{soul}
\sethlcolor{kahighlight}
\RequirePackage{url}
\RequirePackage{csquotes}
\RequirePackage{fontawesome5}

%------------------------------ Captions ------------------------------
\RequirePackage[labelfont={bf,sf,color=kanavy},
                font={small},
                labelsep=quad,
                justification=justified,
                singlelinecheck=true]{caption}
\RequirePackage{subcaption}

%-------------------------------- Lists -------------------------------
\RequirePackage{enumitem}
\setlist{topsep=3pt, itemsep=2pt, parsep=0pt}
\setlist[itemize,1]{label=\textcolor{kanavy}{\small\textbullet}}
\setlist[itemize,2]{label=\textcolor{kanavy}{\footnotesize$\circ$}}
\setlist[enumerate,1]{label=\textcolor{kanavy}{\sffamily\bfseries\arabic*.}}
\setlist[enumerate,2]{label=\textcolor{kanavy}{\sffamily\alph*.}}

%------------------------- Section headings ---------------------------
\RequirePackage{titlesec}
\titleformat{\section}
  {\sffamily\bfseries\Large\color{black}}
  {\textcolor{kanavy}{\thesection}}{0.7em}{}
\titleformat{\subsection}
  {\sffamily\bfseries\large\color{black}}
  {\textcolor{kanavy}{\thesubsection}}{0.7em}{}
\titleformat{\subsubsection}
  {\sffamily\bfseries\normalsize\color{black}}
  {\textcolor{kanavy}{\thesubsubsection}}{0.7em}{}
\titleformat{\paragraph}[runin]
  {\sffamily\bfseries\normalsize\color{black}}{}{0pt}{}[.]
\titlespacing*{\section}{0pt}{2.4ex plus .6ex minus .2ex}{1.4ex}
\titlespacing*{\subsection}{0pt}{2.0ex plus .5ex minus .2ex}{1.1ex}
\titlespacing*{\subsubsection}{0pt}{1.8ex plus .4ex minus .2ex}{0.9ex}
\titlespacing*{\paragraph}{0pt}{1.4ex plus .4ex}{0.7em}

%-------------------------- Table of contents -------------------------
\RequirePackage{tocloft}
\setcounter{tocdepth}{2}
\renewcommand{\cftsecfont}{\sffamily\bfseries\color{black}}
\renewcommand{\cftsecpresnum}{\bgroup\color{kanavy}}
\renewcommand{\cftsecaftersnum}{\egroup}
\renewcommand{\cftsubsecfont}{\sffamily\small\color{black}}
\renewcommand{\cftsubsecpresnum}{\bgroup\color{kanavy}}
\renewcommand{\cftsubsecaftersnum}{\egroup}
\renewcommand{\cftsubsecpagefont}{\sffamily\small\color{black}}
\renewcommand{\cftsecleader}{\hfill}
\renewcommand{\cftsubsecleader}{\textcolor{kanavy!45}{\cftdotfill{1.5}}}
\setlength{\cftbeforesecskip}{7pt}
\setlength{\cftbeforesubsecskip}{2pt}

%----------------------------- Hyperlinks -----------------------------
\RequirePackage[colorlinks=true,
  linkcolor=kanavy, citecolor=kanavy,
  urlcolor=kanavy, filecolor=kanavy]{hyperref}

%---------------------------- Bibliography ----------------------------
\RequirePackage[backend=biber,style=numeric-comp,sorting=none]{biblatex}

%----------------------------- PDF metadata ---------------------------
\AtBeginDocument{%
  \ifdefempty{\ka@shorttitle}%
    {\hypersetup{pdftitle={\ka@title}}}%
    {\hypersetup{pdftitle={\ka@shorttitle}}}%
  \hypersetup{pdfcreator={KAUST Academy Report Template}}%
}

%---------------------------- Code listings ---------------------------
\RequirePackage{listings}
\lstset{
  basicstyle=\small\ttfamily\color{kaink},
  keywordstyle=\bfseries\color{kanavy},
  stringstyle=\color{kanavy!80!black},
  commentstyle=\itshape\color{kagray},
  numberstyle=\tiny\color{kagray!70},
  backgroundcolor=\color{kanavy!4},
  frame=none,
  xleftmargin=12pt,
  numbers=left, numbersep=14pt,
  breaklines=true, showstringspaces=false,
  aboveskip=10pt, belowskip=8pt, tabsize=4,
  literate={~}{{$\sim$}}1
}

%----------------------- The signature prism rule ---------------------
% A full-width bar: mostly navy, ending in the four brand facets —
% an echo of the faceted beacon in the KAUST Academy logo.
\newcommand{\kaprismrule}[1]{%
  \noindent{\color{kanavy}\rule{\linewidth}{#1}}\par
}

%--------------------------- Callout boxes ----------------------------
\RequirePackage[skins,breakable]{tcolorbox}

% Generic accent box:  \begin{kabox}[<accent color>]{<Title>} ... \end{kabox}
\newtcolorbox{kabox}[2][kanavy]{%
  enhanced, breakable,
  colback=#1!6!white,
  colframe=#1!45!white,
  boxrule=0.7pt,
  arc=2.5mm,
  left=4mm, right=4mm, top=3mm, bottom=3mm,
  before skip=10pt, after skip=10pt,
  before upper={{\sffamily\bfseries\color{#1!55!black}#2}\par\vspace{3pt}}%
}

% Ready-made semantic boxes
\newenvironment{insight}{\begin{kabox}[kateal]{\faLightbulb\hspace{0.5em}Key Insight}}{\end{kabox}}
\newenvironment{takeaway}{\begin{kabox}[kanavy]{\faFlag\hspace{0.5em}Takeaway}}{\end{kabox}}
\newenvironment{kanote}{\begin{kabox}[kagold]{\faInfoCircle\hspace{0.5em}Note}}{\end{kabox}}
\newenvironment{kaalert}{\begin{kabox}[kaorange]{\faExclamationTriangle\hspace{0.5em}Attention}}{\end{kabox}}

%--------------------------- Report fields ----------------------------
\newcommand{\ka@subject}{}
\newcommand{\ka@topic}{}
\newcommand{\ka@title}{}
\newcommand{\ka@shorttitle}{}
\newcommand{\ka@academylogo}{}
\newcommand{\ka@kaustlogo}{}
\newcommand{\ka@date}{\today}
\newcommand{\ka@correspondence}{}
\newcommand{\ka@coderepo}{}
\newcommand{\ka@projectpage}{}
\newcommand{\ka@abstract}{}
\newcommand{\ka@disclaimer}{}

\newcommand{\subject}[1]{\renewcommand{\ka@subject}{#1}}
\newcommand{\topic}[1]{\renewcommand{\ka@topic}{#1}}
\newcommand{\ttitle}[1]{\renewcommand{\ka@title}{#1}}
\newcommand{\shorttitle}[1]{\renewcommand{\ka@shorttitle}{#1}}
\newcommand{\setacademylogo}[1]{\renewcommand{\ka@academylogo}{#1}}
\newcommand{\setkaustlogo}[1]{\renewcommand{\ka@kaustlogo}{#1}}
\newcommand{\reportdate}[1]{\renewcommand{\ka@date}{#1}}
\newcommand{\correspondence}[1]{\renewcommand{\ka@correspondence}{#1}}
\newcommand{\coderepo}[1]{\renewcommand{\ka@coderepo}{#1}}
\newcommand{\projectpage}[1]{\renewcommand{\ka@projectpage}{#1}}
\newcommand{\reportabstract}[1]{\renewcommand{\ka@abstract}{#1}}
\newcommand{\disclaimer}[1]{\renewcommand{\ka@disclaimer}{#1}}

%------------------------ Participant plumbing ------------------------
% \studentinfo{Name}{email} and \mentorinfo{Name}{email} accumulate
% into name / email lists that the cover typesets nicely.
\newcommand{\ka@students}{}
\newcommand{\ka@studentemails}{}
\newcommand{\ka@mentors}{}
\newif\ifka@firststudent \ka@firststudenttrue
\newif\ifka@firstmentor  \ka@firstmentortrue
\newcounter{ka@studentmod}

\newcommand{\ka@addparticipant}[2]{%
  \ifka@firststudent\ka@firststudentfalse\else
    \ifnum\value{ka@studentmod}=0
      \g@addto@macro\ka@students{,\\[3pt]}%
      \g@addto@macro\ka@studentemails{,\\[2pt]}%
    \else
      \g@addto@macro\ka@students{,\hspace{0.55em}}%
      \g@addto@macro\ka@studentemails{,\hspace{0.5em}}%
    \fi
  \fi
  \stepcounter{ka@studentmod}%
  \ifnum\value{ka@studentmod}=3 \setcounter{ka@studentmod}{0}\fi
  \g@addto@macro\ka@students{#1}%
  \g@addto@macro\ka@studentemails{\ka@printemail{#2}}%
}
% Catcode-safe email printing (tolerates _ and other specials)
\newcommand{\ka@printemail}[1]{\mbox{\href{mailto:\detokenize{#1}}{\detokenize{#1}}}}
\newcommand{\studentinfo}[2]{%
  \ka@addparticipant{\mbox{\textbf{#1}}}{#2}}
\newcommand{\mentorinfo}[2]{%
  
\ka@addparticipant{\mbox{\textbf{#1}}}{#2}}
\newcommand{\participants}[1]{#1}

%--------------------------- Cover metadata ---------------------------
\newcommand{\ka@metaline}[3]{%
   \noindent\makebox[1.2em][l]{\textcolor{black}{#1}}%
  {\sffamily\bfseries\color{black}#2:}\hspace{0.55em}#3\par\vspace{2.5pt}}
% Catcode-safe URL printing (tolerates _ ~ # in stored URLs)
\newcommand{\ka@printurl}[1]{\expandafter\ka@printurl@i\expandafter{#1}}
% \newcommand{\ka@printurl@i}[1]{\href{\detokenize{#1}}{\small\ttfamily\detokenize{#1}}}
\newcommand{\ka@printurl@i}[1]{%
  \begingroup\hypersetup{urlcolor=kanavy}%
  \href{\detokenize{#1}}{\small\ttfamily\detokenize{#1}}%
  \endgroup}

%------------------------------ Cover page ----------------------------
\newcommand{\buildcover}{%
\begin{titlepage}
  \setlength{\parindent}{0pt}%
  % --- logo band ---
  \begin{minipage}[c]{0.48\textwidth}
    \ifdefempty{\ka@academylogo}{}{\includegraphics[height=2.1cm]{\ka@academylogo}}%
  \end{minipage}\hfill
  \begin{minipage}[c]{0.48\textwidth}
    \raggedleft
    \ifdefempty{\ka@kaustlogo}{}{\includegraphics[height=1.8cm]{\ka@kaustlogo}}%
  \end{minipage}\par
  \vspace{2.5mm}
  \kaprismrule{2.2pt}%
  % \vspace{1mm}

  % --- program line ---
  \begin{center}
    \vspace{-5mm}

    % --- title block ---
    {\katitlefont\bfseries\fontsize{18.5}{29}\selectfont\color{black}\ka@title\par}
    \ifdefempty{\ka@topic}{}{%
      % \vspace{-2.2mm}
      {\sffamily\large\color{kanavy!50!black}\ka@topic\par}}
      \vspace{2mm}
    \kaprismrule{2.2pt}%
    \vspace{3.5mm}

    % --- authors ---
    \ifdefempty{\ka@students}{}{%
      {\rmfamily\ka@students\par}
      \vspace{2.2mm}
      {\hypersetup{urlcolor=kagray}%
       \fontsize{8.5}{9.5}\selectfont\ttfamily\color{kagray}\ka@studentemails\par}}
    
  \end{center}
  \vspace{1.0mm}

  % --- abstract box ---
  \ifdefempty{\ka@abstract}{}{%
    \begin{tcolorbox}[enhanced, breakable,
        colback=white!3!white, colframe=kanavy!90!white,
        arc=3mm, boxrule=0.7pt,
        left=5.5mm, right=5.5mm, top=4mm, bottom=4.5mm]
      \begin{center}
        {\sffamily\bfseries\large\color{kanavy}Abstract}
      \end{center}
      \vspace{-1mm}
      \ka@abstract
    \end{tcolorbox}
    \vspace{4mm}}

  % --- metadata lines ---
  {\small
    \ka@metaline{\faCalendar*}{Date}{\ka@date}%
    \ifdefempty{\ka@correspondence}{}{\ka@metaline{\faEnvelope}{Correspondence}{\ka@correspondence}}%
    \ifdefempty{\ka@coderepo}{}{\ka@metaline{\faGithub}{Code}{\ka@printurl{\ka@coderepo}}}%
    \ifdefempty{\ka@projectpage}{}{\ka@metaline{\faGlobe}{Project Page}{\ka@printurl{\ka@projectpage}}}%
  }

  \vfill
  % --- footer band ---
  \ifdefempty{\ka@disclaimer}{}{%
    {\centering\scriptsize\itshape\color{kagray}\ka@disclaimer\par}
    \vspace{2.5mm}}
  % \kaprismrule{1.1pt}%
  % \vspace{2mm}
  % {\centering\sffamily\small\color{black}%
  %        KAUST Academy AI Summer School 2026\par}
\end{titlepage}}

%---------------------------- Page furniture --------------------------
\RequirePackage{fancyhdr}
\newcommand{\buildmargins}{%
  \pagestyle{fancy}
  \fancyhf{}
  \renewcommand{\headrulewidth}{0pt}
  \renewcommand{\footrulewidth}{0pt}
  \fancyhead[L]{\ifdefempty{\ka@academylogo}{}{\raisebox{-2pt}{\includegraphics[height=1.3cm]{\ka@academylogo}}}}
  \fancyhead[R]{\sffamily\small\color{black}%
    \ifdefempty{\ka@shorttitle}{\ka@title}{\ka@shorttitle}}
  \fancyhead[C]{}
  \fancyfoot[L]{\sffamily\footnotesize\color{black}\ka@subject}
  \fancyfoot[R]{\sffamily\small\bfseries\color{black}\thepage}
  % thin navy hairline under the header
  \fancyheadoffset{0pt}
  \renewcommand{\headrule}{{\color{kanavy}\hrule width\headwidth height 0.6pt}}
  \renewcommand{\headrulewidth}{0.6pt}
}

%-------------------------- Table of contents -------------------------
\newcommand{\toc}{%
  \clearpage
  {\hypersetup{linkcolor=kaink}\tableofcontents}%
  \clearpage
}

%------------------------- Legacy compatibility ------------------------
% Old template field names kept as no-op aliases where behavior changed.
\newcommand{\reporttitle}{\ka@title}
\newcommand{\reporttopic}{\ka@topic}
\newcommand{\reportsubject}{\ka@subject}

\endinput
