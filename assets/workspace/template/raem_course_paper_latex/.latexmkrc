# vim: set ft=perl:
$xelatex = 'xelatex -halt-on-error -interaction=nonstopmode -file-line-error %O %S';
$pdf_mode = 5;
$postscript_mode = $dvi_mode = 0;
$clean_ext = '.aux .bbl equ glo gls hd idx ilg ind lof lot out blg log thm toc synctex.gz lofEN lotEN equEN cquprint';
$makeindex = 'makeindex -s gind.ist %O -o %D %S';
add_cus_dep('glo', 'gls', 0, 'makeglo2gls');
sub makeglo2gls {
    system("makeindex -s gglo.ist -o \"$_[0].gls\" \"$_[0].glo\"");
}

$bibtex = 'bibtex %O %B';
