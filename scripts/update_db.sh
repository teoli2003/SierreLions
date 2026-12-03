echo "[\033[38;5;208mUpdate top scorers\033[0m]"
echo "[\033[33m... for Sierre Lions 1\033[0m]"
python ./topscorer-extractor/ssh_topscorers.py --league 292 --dedupe --club "Sierre Lions" -o ../content/equipes/premiere.md
echo "[\033[33m... for Sierre Lions 2]\033[0m"
python ./topscorer-extractor/ssh_topscorers.py --league 2105 --dedupe --club "Sierre Lions" -o ../content/equipes/equipe2.md
echo "[\033[33m... for Sierre Lions U18\033[0m]"
python ./topscorer-extractor/ssh_topscorers.py --league 296 --dedupe --club "Sierre Lions" -o ../content/equipes/u18.md
echo "[\033[33m... for SHC Valais Femmes\033[0m]"
python ./topscorer-extractor/ssh_topscorers.py --league 295 --dedupe --club "SHC Valais Femmes" -o ../content/equipes/feminine.md

echo "[\033[38;5;208mUpdate standings\033[0m]"
echo "[\033[33m... for Sierre Lions 1\033[0m]"
python ./standings-extractor/ssh_standings.py --league 292 -o ../content/equipes/premiere.md
echo "[\033[33m... for Sierre Lions 2\033[0m]"
python ./standings-extractor/ssh_standings.py --league 2105 -o ../content/equipes/equipe2.md
echo "[\033[33m... for Sierre Lions U18\033[0m]"
python ./standings-extractor/ssh_standings.py --league 296 -o ../content/equipes/u18.md
echo "[\033[33m... for SHC Valais Femmes\033[0m]"
python ./standings-extractor/ssh_standings.py --league 295 -o ../content/equipes/feminine.md

echo "[\033[38;5;208mUpdate fixtures\033[0m]"
echo "[\033[33m... for Sierre Lions 1\033[0m]"
python ./fixture-extractor/ssh_fixtures.py --league 292 300 --team "Sierre Lions 1" -o ../content/equipes/premiere.md
echo "[\033[33m... for Sierre Lions 2\033[0m]"
python ./fixture-extractor/ssh_fixtures.py --league 294 300 --team "Sierre Lions 2" -o ../content/equipes/equipe2.md
echo "[\033[33m... for Sierre Lions U18\033[0m]"
python ./fixture-extractor/ssh_fixtures.py --league 296 --team "Sierre Lions U18" -o ../content/equipes/u18.md
echo "[\033[33m... for SHC Valais Femmes\033[0m]"
python ./fixture-extractor/ssh_fixtures.py --league 295 --team "SHC Valais Femmes" -o ../content/equipes/feminine.md
echo "[\033[33m... for SHC Valais U9\033[0m]"
python ./fixture-extractor/ssh_fixtures.py --league 2112 --team "SHC Valais U9" -o ../content/equipes/u9.md
echo "[\033[33m... for SHC Valais U12\033[0m]"
python ./fixture-extractor/ssh_fixtures.py --league 2111 --team "SHC Valais U12" -o ../content/equipes/u12.md

echo "[\033[38;5;208mUpdate previous results\033[0m]"
echo "[\033[33m... for Sierre Lions 1\033[0m]"
python ./result-extractor/ssh_results.py --league 292 300 --team "Sierre Lions 1" -o ../content/equipes/premiere.md
echo "[\033[33m... for Sierre Lions 2\033[0m]"
python ./result-extractor/ssh_results.py --league 294 300 --team "Sierre Lions 2" -o ../content/equipes/equipe2.md
echo "[\033[33m... for Sierre Lions U18\033[0m]"
python ./result-extractor/ssh_results.py --league 296 --team "Sierre Lions U18" -o ../content/equipes/u18.md
echo "[\033[33m... for SHC Valais Femmes\033[0m]"
python ./result-extractor/ssh_results.py --league 295 --team "SHC Valais Femmes" -o ../content/equipes/feminine.md
echo "[\033[33m... for Sierre Lions U12\033[0m]"
python ./result-extractor/ssh_results.py --league 2111 --team "SHC Valais U12" -o ../content/equipes/u12.md
echo "[\033[33m... for Sierre Lions U9\033[0m]"
python ./result-extractor/ssh_results.py --league 2112 --team "SHC Valais U9" -o ../content/equipes/u9.md
