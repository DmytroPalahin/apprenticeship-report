# latexmk configuration of the report: LuaLaTeX, biber, makeglossaries.
#
# latexmk reads this file when it is started from src/, which is what `make`, the
# CI and an editor do:
#
#   cd src && latexmk apprenticeship-report-fr.tex
#
# Paths are relative on purpose: the repository may live in a folder whose name
# contains spaces.

$pdf_mode        = 4;    # lualatex
$dvi_mode        = 0;
$postscript_mode = 0;
$lualatex        = 'lualatex -interaction=nonstopmode -halt-on-error -file-line-error %O %S';
$bibtex_use      = 2;    # run biber when needed, delete the .bbl on clean
$max_repeat      = 6;

# the class, its packages and the shared figures
ensure_path('TEXINPUTS', './common//');

# glossary and list of acronyms: makeglossaries turns .glo/.acn into .gls/.acr
add_cus_dep('glo', 'gls', 0, 'run_makeglossaries');
add_cus_dep('acn', 'acr', 0, 'run_makeglossaries');

sub run_makeglossaries {
    my ($base_name, $path) = fileparse($_[0]);
    my @command = ('makeglossaries', '-q', '-d', $path, $base_name);
    print "latexmk: @command\n" unless $silent;
    return system @command;
}

push @generated_exts, 'glo', 'gls', 'glg', 'acn', 'acr', 'alg', 'ist';
$clean_ext .= ' bbl run.xml glo gls glg acn acr alg ist';

# macOS only: biber is shipped as a universal binary that unpacks itself with
# `lipo -extract_family`, an option that recent Xcode command line tools no longer
# have ("extracting arm64 binary with lipo failed"). When biber cannot start, a
# single-architecture copy is cut once with `lipo -thin` and used instead.
if ($^O eq 'darwin' && `biber --version 2>&1` !~ /biber version/) {
    chomp(my $universal = `command -v biber`);
    chomp(my $arch = `uname -m`);
    my $thin = "/tmp/latexmk-biber-$arch";
    if ($universal ne '' && !-x $thin) {
        system('/usr/bin/lipo', $universal, '-thin', $arch, '-output', $thin);
    }
    $biber = "$thin %O %S" if -x $thin;
}
