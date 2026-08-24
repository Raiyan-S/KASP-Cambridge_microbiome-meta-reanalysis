\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{report}[2026/07/11 KAUST Academy Lab Report template]
\LoadClass[a4paper,12pt]{article}

%--------------------------- Packages ---------------------------
\RequirePackage[english]{babel}
\RequirePackage[utf8]{inputenc}
\RequirePackage[T1]{fontenc}
\RequirePackage[section]{placeins}
\RequirePackage{mathtools}
\RequirePackage{siunitx}
\RequirePackage{float}
\RequirePackage{graphicx}
\RequirePackage[justification=centering]{caption}
\RequirePackage{subcaption}
\RequirePackage{fancyhdr}
\RequirePackage{url}
\RequirePackage[hidelinks]{hyperref}
\RequirePackage{booktabs}
\RequirePackage{longtable}
\RequirePackage{soul}
\RequirePackage[backend=biber,style=numeric]{biblatex}
\RequirePackage{csquotes}
\RequirePackage[left=2.5cm,right=2.5cm,top=2cm,bottom=3.5cm]{geometry}

%------------------------- Report fields ------------------------
% Each field has an empty default and a setter, so the template
% still compiles even if a field is left unset in main.tex.
\newcommand{\reportsubject}{}
\newcommand{\reporttopic}{}
\newcommand{\reporttitle}{}
\newcommand{\reportparticipants}{}
\newcommand{\academylogo}{}
\newcommand{\kaustlogo}{}

\newcommand{\subject}[1]{\renewcommand{\reportsubject}{#1}}
\newcommand{\topic}[1]{\renewcommand{\reporttopic}{#1}}
\newcommand{\ttitle}[1]{\renewcommand{\reporttitle}{#1}}
\newcommand{\participants}[1]{\renewcommand{\reportparticipants}{#1}}
\newcommand{\setacademylogo}[1]{\renewcommand{\academylogo}{#1}}
\newcommand{\setkaustlogo}[1]{\renewcommand{\kaustlogo}{#1}}

%----------------------- Participant entries --------------------
\newcommand{\studentinfo}[2]{%
\begin{minipage}{0.9\textwidth}
\centering
\fontsize{10pt}{11pt}\selectfont
\textbf{#1} \\[2pt]
\textit{#2} \\
\vspace{0.5cm}
\end{minipage}
}

\newcommand{\mentorinfo}[2]{%
\begin{minipage}{0.9\textwidth}
\centering
\fontsize{10pt}{11pt}\selectfont
\textbf{Mentor: #1} \\[2pt]
\textit{#2} \\
\vspace{0.5cm}
\end{minipage}
}

%------------------------ Page furniture ------------------------
% Header: KAUST Academy logo first, then KAUST logo.
\newcommand{\buildmargins}{%
\pagestyle{fancy}
\fancyheadoffset{1cm}
\setlength{\headheight}{2cm}
\lhead{%
  \includegraphics[height=1.6cm]{\academylogo}%
  \includegraphics[height=1.6cm]{\kaustlogo}%
}
\rhead{\nouppercase{\leftmark}}
\rfoot{\thepage}
\cfoot{\textbf{\reporttopic}}
\lfoot{\reportsubject}
}

%--------------------------- Cover page -------------------------
% Cover: KAUST Academy logo first (left), then KAUST logo (right).
\newcommand{\buildcover}{%
\begin{titlepage}
    \includegraphics[width=0.35\textwidth]{\academylogo}
    \hfill
    \includegraphics[width=0.35\textwidth]{\kaustlogo}

    \vspace{2cm}
    \centering
    {\Large \reportsubject \par}
    \vspace{2cm}
    \rule{\linewidth}{0.2mm} \\[0.4cm]
    {\huge \bfseries \reporttitle \par}
    \vspace{0.25cm}
    {\reporttopic \par}
    \rule{\linewidth}{0.2mm} \\[0.4cm]
    \vspace{2cm}

    \begin{minipage}{\textwidth}
        \centering
        \reportparticipants
    \end{minipage}

    \vfill
    {\large \today \par}
    \vspace{3cm}
\end{titlepage}
}

%----------------------- Table of contents ----------------------
\newcommand{\toc}{%
\tableofcontents
\newpage
}
