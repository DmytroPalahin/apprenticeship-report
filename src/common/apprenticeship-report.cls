% apprenticeship-report.cls
%
% Document class of the apprenticeship report. LuaLaTeX only.
%
% The class loads KOMA-Script `scrreprt` and then one package per concern, all in
% packages/. Each package can be read on its own; the order below matters only
% where a comment says so.
%
%   \documentclass[fr]{apprenticeship-report}    French edition (default)
%   \documentclass[en]{apprenticeship-report}    English edition
%   \documentclass[fr,draft]{...}                marks overfull lines, skips images
%
% The authoring commands (\mission, \missioncard, takeaways, code, ...) are
% described in docs/authoring-guide.md.
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{apprenticeship-report}[2026/11/30 v1.0.0 Apprenticeship report]

% ---------------------------------------------------------------------------
% options
% ---------------------------------------------------------------------------
\newif\ifaprfrench
\aprfrenchtrue

\DeclareOption{fr}{\aprfrenchtrue}
\DeclareOption{en}{\aprfrenchfalse}
\DeclareOption{draft}{\PassOptionsToClass{draft=true}{scrreprt}}
\DeclareOption*{%
  \ClassError{apprenticeship-report}{Unknown option `\CurrentOption'}%
    {The options are: fr, en, draft.}%
}
\ProcessOptions\relax

\RequirePackage{iftex}
\RequireLuaTeX

% ---------------------------------------------------------------------------
% base class
% ---------------------------------------------------------------------------
\LoadClass[
  fontsize=11pt,
  oneside,
  parskip=half-,          % space between paragraphs, no indentation
  numbers=noenddot,       % "4.1 Title", never "4.1. Title"
  chapterprefix=false,
  open=any,
  bibliography=totoc,
]{scrreprt}

% ---------------------------------------------------------------------------
% packages of the class
% ---------------------------------------------------------------------------
\RequirePackage{apr-i18n}       % babel, quotes, \bi, localised strings
\RequirePackage{apr-fonts}      % Source Serif 4, Inter, JetBrains Mono, icons
\RequirePackage{apr-colors}     % palette and the colour theme of each part
\RequirePackage{apr-layout}     % page, headings, running heads, table of contents
\RequirePackage{apr-figures}    % figures, tables, TikZ styles of the diagrams
\RequirePackage{apr-boxes}      % mission card, takeaways, notes, key figures
\RequirePackage{apr-code}       % listings
\RequirePackage{apr-refs}       % links, references, glossary, bibliography (loads hyperref: keep late)
\RequirePackage{apr-titlepage}  % metadata and cover page

% ---------------------------------------------------------------------------
% content files
% ---------------------------------------------------------------------------
% main.tex lists the content with \reportfile{<path>}: it reads <lang>/<path>.tex.
%
% A partial build takes only the files whose path starts with one of the prefixes
% of the environment variable REPORT_ONLY (comma-separated), for instance
%
%   REPORT_ONLY=year-2/s1 latexmk apprenticeship-report-fr.tex      (make draft ONLY=year-2/s1)
%
% \reportiffull{<code>} runs <code> only in a full build (cover, table of contents).
\providecommand*{\reportlang}{\aprlangcode}
\edef\reportonly{\directlua{tex.sprint(-2, os.getenv("REPORT_ONLY") or "")}}

\ExplSyntaxOn
\bool_new:N \l__apr_selected_bool

\NewDocumentCommand \reportfile { m }
  {
    \tl_if_empty:NTF \reportonly
      { \input { \reportlang / #1 } }
      {
        \bool_set_false:N \l__apr_selected_bool
        \clist_map_inline:Nn \reportonly
          {
            \str_if_eq:eeT
              { \str_range:nnn {#1} { 1 } { \str_count:n {##1} } } { \tl_to_str:n {##1} }
              { \bool_set_true:N \l__apr_selected_bool }
          }
        \bool_if:NT \l__apr_selected_bool { \input { \reportlang / #1 } }
      }
  }

\NewDocumentCommand \reportiffull { +m }
  {
    \tl_if_empty:NT \reportonly {#1}
  }
\ExplSyntaxOff

\endinput
