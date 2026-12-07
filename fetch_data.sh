#!/bin/bash
# Fetch sources. The Wikisource-derived corpus (CC BY-SA 4.0) is also included in data/kss_corpus.json.
set -e; mkdir -p data/raw/wikisource; cd data/raw
curl -sfL -o kane2009list.html https://www.babelstone.co.uk/Khitan/Kane2009List.html
cd wikisource
for t in "Epitaph_for_Yel%C3%BC_Dilie" "Epitaph_for_Xiao_Hudujin" "Epitaph_for_Empress_Xuanyi" "Epitaph_for_Grand_Preceptor_Shilu" "%E5%A4%A7%E9%87%91%E7%9A%87%E5%BC%9F%E9%83%BD%E7%B5%B1%E7%B6%93%E7%95%A5%E9%83%8E%E5%90%9B%E8%A1%8C%E8%A8%98" "Khitan_inscription_A_on_the_White_Pagoda_at_Hohhot" "Khitan_inscription_B_on_the_White_Pagoda_at_Hohhot" "Kaesong_mirror_inscription"; do
  n=$(python3 -c "import urllib.parse,sys;print(urllib.parse.unquote(sys.argv[1]).replace(' ','_')[:40])" "$t")
  curl -sfL -o "$n.wiki" "https://wikisource.org/w/index.php?title=$t&action=raw"; sleep 1; done
