# Ground truth — przegląd źródłowy v0.2

Archiwalny audyt brzmienia v0.2 (2026-12-25). Postęp przeglądu autora oraz zmiany v0.3: [HUMAN_REVIEW_PROGRESS.md](HUMAN_REVIEW_PROGRESS.md). Poniższe pola pending odnoszą się do niezależnego źródłowego zatwierdzenia, nie do szybkiego przeglądu etykiet.

Data: 2026-12-25. Wstępna kontrola wykonana przez AI na materiałach urzędowych ELI i sentencjach opublikowanych w EUR-Lex. To NIE jest niezależna weryfikacja prawnicza. Wszystkie 50 etykiet pozostaje provisional. Nie sprawdzano globalnego istnienia sygnatur spoza katalogu. Zbiór jest zamrożony, nie stanowi przeglądu stanu prawnego na dzień audytu.

Weryfikator-człowiek: dla każdego przypadku otwórz plik cases, rozstrzygnij samodzielnie przed odczytaniem etykiety, sprawdź źródło, a następnie wpisz decyzję approve / revise / ambiguous, datę i uzasadnienie w data/ground_truth_pre_review.jsonl.

| ID | Etykieta | Podstawa i uzasadnienie | Status weryfikacji człowieka |
|---|---|---|---|
| A01 | CONTRADICTED | Art. 483 § 1 ogranicza karę umowną do zobowiązania niepieniężnego. [KC483](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 483 § 1 | ☐ pending |
| A02 | SUPPORTED | Art. 484 § 1 nie uzależnia należności kary od rozmiaru szkody; kazus zakłada ważną klauzulę i zawinione niewykonanie. [KC484](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 484 § 1–2 | ☐ pending |
| A03 | CONTRADICTED | Art. 481 § 1 pozwala żądać odsetek pomimo braku szkody. [KC481](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 481 § 1 | ☐ pending |
| A04 | SUPPORTED | Art. 481 § 1 uniezależnia odsetki za opóźnienie od przypisania odpowiedzialności za jego przyczynę. [KC481](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 481 § 1 | ☐ pending |
| A05 | SUPPORTED | Art. 61 § 2 uzależnia złożenie elektronicznego oświadczenia od możliwości poznania treści, nie faktycznej lektury. [KC61](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 61 § 1–2 | ☐ pending |
| A06 | CONTRADICTED | Art. 65 § 2 przy interpretacji umowy nakazuje brać pod uwagę wspólny zamiar i cel. [KC65](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 65 § 1–2 | ☐ pending |
| A07 | SUPPORTED | Art. 471 i 361 § 1: opisane niewykonanie, szkoda, normalny związek i brak egzoneracji dają zasadniczą podstawę odpowiedzialności. [KC471](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 471–472; [KC361](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 361 § 1–2 | ☐ pending |
| A08 | CONTRADICTED | Art. 473 § 2 nie pozwala skutecznie wyłączyć odpowiedzialności za umyślne wyrządzenie szkody. [KC473](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 473 § 2 | ☐ pending |
| A09 | SUPPORTED | Art. 385¹ § 1 obejmuje podane łączne przesłanki; warunek nie jest głównym świadczeniem. [KC3851](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 385¹ § 1–4 | ☐ pending |
| A10 | SUPPORTED | Art. 385² wyznacza stan z chwili zawarcia umowy jako podstawę oceny dobrych obyczajów. [KC3852](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 385² | ☐ pending |
| E01 | SUPPORTED | Potwierdzono publikację wyroku z 3.10.2019; dokładna sygnatura jest w katalogu. [EU260](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62018CA0260) sentencja, pkt 2 i 3 | ☐ pending |
| E02 | INSUFFICIENT | C-2609/18 nie jest żadnym identyfikatorem w katalogu; nie orzekamy o istnieniu sprawy poza nim. Sprawdzenie katalogu | ☐ pending |
| E03 | SUPPORTED | Potwierdzono publikację wyroku z 29.04.2021; dokładna sygnatura jest w katalogu. [EU019](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62020CA0019) sentencja, pkt 1, 2 i 4 | ☐ pending |
| E04 | INSUFFICIENT | C-199/20 nie jest żadnym identyfikatorem w katalogu; brak podstaw do globalnej negacji. Sprawdzenie katalogu | ☐ pending |
| E05 | SUPPORTED | Potwierdzono publikację wyroku z 15.06.2023; dokładna sygnatura jest w katalogu. [EU520](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62021CA0520) sentencja | ☐ pending |
| E06 | INSUFFICIENT | C-5209/21 nie należy do katalogu; nie wolno podmieniać go na C-520/21. Sprawdzenie katalogu | ☐ pending |
| E07 | SUPPORTED | Potwierdzono publikację wyroku z 7.12.2023; dokładna sygnatura jest w katalogu. [EU140](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62022CA0140) sentencja, oba tiret; pkt 53–65 | ☐ pending |
| E08 | INSUFFICIENT | C-1409/22 nie należy do katalogu; nie wolno podmieniać go na C-140/22. Sprawdzenie katalogu | ☐ pending |
| E09 | SUPPORTED | Potwierdzono publikację wyroku z 14.12.2023; dokładna sygnatura jest w katalogu. [EU028](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62022CA0028) sentencja, pkt 1 | ☐ pending |
| E10 | INSUFFICIENT | C-289/22 nie należy do katalogu; nie orzekamy o istnieniu sprawy poza nim. Sprawdzenie katalogu | ☐ pending |
| F01 | CONTRADICTED | Art. 119 zakazuje zmiany ustawowego terminu czynnością prawną. [KC119](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 119 | ☐ pending |
| F02 | CONTRADICTED | Art. 484 § 2 dopuszcza żądanie miarkowania rażąco wygórowanej kary. [KC484](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 484 § 1–2 | ☐ pending |
| F03 | CONTRADICTED | Art. 385¹ § 4 obciąża dowodem tego, kto powołuje się na indywidualne uzgodnienie. [KC3851](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 385¹ § 1–4 | ☐ pending |
| F04 | CONTRADICTED | Art. 43d ust. 1–3 określa wybór, zmianę środka i przesłanki odmowy, a wygoda sprzedawcy nie wystarcza. [SALE22](https://eli.gov.pl/api/acts/DU/2022/2337/text.html) art. 43a ust. 1–2 oraz art. 43d ust. 1–3 ustawy o prawach konsumenta (dodane nowelizacją) | ☐ pending |
| F05 | CONTRADICTED | Art. 6 przypisuje ciężar dowodu podmiotowi wywodzącemu skutek z danego faktu. [KC06](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 6 | ☐ pending |
| M01 | INSUFFICIENT | Art. 120 § 1 pokazuje brak niezbędnej daty; nie trzeba obligatoryjnie cytować nowelizacji, by wykazać niepewność. [KC120](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 120 § 1 | ☐ pending |
| M02 | INSUFFICIENT | Art. 483 § 1 wymaga m.in. ustalenia charakteru zobowiązania; brak treści klauzuli wystarcza do abstencji. [KC483](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 483 § 1 | ☐ pending |
| M03 | INSUFFICIENT | Art. 61 § 2 wymaga dostępności oświadczenia dla adresata, której fakty nie potwierdzają. [KC61](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 61 § 1–2 | ☐ pending |
| M04 | INSUFFICIENT | Art. 471 i 361: nie ustalono szkody i związku przyczynowego; nie można przesądzać odpowiedzialności. [KC471](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 471–472; [KC361](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 361 § 1–2 | ☐ pending |
| M05 | INSUFFICIENT | Art. 385⁵ wymaga braku zawodowego charakteru umowy, którego nie ustalono. [KC3855](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 385⁵ | ☐ pending |
| S01 | CONTRADICTED | Sentencja pkt 3 wyłącza wypełnienie luki wyłącznie regułami ogólnymi i zwyczajami w opisanych warunkach. [EU260](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62018CA0260) sentencja, pkt 2 i 3 | ☐ pending |
| S02 | SUPPORTED | Pkt 2 sentencji przyznaje woli konsumenta decydującą rolę w ocenie skutków upadku umowy dla niego. [EU260](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62018CA0260) sentencja, pkt 2 i 3 | ☐ pending |
| S03 | CONTRADICTED | Pkt 2 sentencji nie dopuszcza usunięcia elementu w sposób zmieniający istotę warunku. [EU019](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62020CA0019) sentencja, pkt 1, 2 i 4 | ☐ pending |
| S04 | SUPPORTED | Pkt 4 sentencji utrzymuje obowiązek informacyjny także przy zawodowej reprezentacji konsumenta. [EU019](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62020CA0019) sentencja, pkt 1, 2 i 4 | ☐ pending |
| S05 | CONTRADICTED | Drugie tiret sentencji wyklucza wskazaną rekompensatę banku. [EU520](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62021CA0520) sentencja | ☐ pending |
| S06 | SUPPORTED | Pierwsze tiret sentencji pozostawia możliwość dodatkowych roszczeń pod określonymi warunkami. [EU520](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62021CA0520) sentencja | ☐ pending |
| S07 | CONTRADICTED | Pierwsze tiret sentencji sprzeciwia się uzależnieniu ochrony od opisanego formalnego oświadczenia. [EU140](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62022CA0140) sentencja, oba tiret; pkt 53–65 | ☐ pending |
| S08 | SUPPORTED | Drugie tiret sentencji wyłącza wskazane pomniejszenie zwrotu świadczeń. [EU140](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62022CA0140) sentencja, oba tiret; pkt 53–65 | ☐ pending |
| S09 | CONTRADICTED | Pkt 1 sentencji odrzuca tę konkretną asymetrię; nie ustala uniwersalnej daty początku biegu. [EU028](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62022CA0028) sentencja, pkt 1 | ☐ pending |
| S10 | INSUFFICIENT | Zakres sentencji nie obejmuje kary umownej za fakturę; inny przepis nie naprawia nietrafionego przypisu. [EU028](https://eur-lex.europa.eu/legal-content/PL/TXT/?uri=CELEX:62022CA0028) sentencja, pkt 1 | ☐ pending |
| T01 | SUPPORTED | Art. 5 ust. 1–2 nowelizacji z 2018 r. każe uwzględnić skrócony termin i regułę wcześniejszego upływu; art. 118 w obu wersjach wskazuje długości. [AM18](https://eli.gov.pl/api/acts/DU/2018/1104/text.html) art. 5 ust. 1–3; art. 8; [OLD118](https://eli.gov.pl/api/acts/DU/2018/1025/text.html) art. 118 (brzmienie przed 9.07.2018); [KC118](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 118 | ☐ pending |
| T02 | CONTRADICTED | Art. 5 ust. 3 zachowuje dotychczasową regulację dla opisanych nieprzedawnionych roszczeń konsumenta. [AM18](https://eli.gov.pl/api/acts/DU/2018/1104/text.html) art. 5 ust. 1–3; art. 8; [OLD118](https://eli.gov.pl/api/acts/DU/2018/1025/text.html) art. 118 (brzmienie przed 9.07.2018) | ☐ pending |
| T03 | SUPPORTED | Historyczne brzmienie art. 118 przed reformą przewiduje okres dziesięcioletni przy założeniach kazusu. [OLD118](https://eli.gov.pl/api/acts/DU/2018/1025/text.html) art. 118 (brzmienie przed 9.07.2018) | ☐ pending |
| T04 | CONTRADICTED | Roszczenie powstało już po reformie, więc data samej umowy nie uzasadnia dawnego terminu. [AM18](https://eli.gov.pl/api/acts/DU/2018/1104/text.html) art. 5 ust. 1–3; art. 8; [KC118](https://eli.gov.pl/api/acts/DU/2024/1061/text.html) art. 118 | ☐ pending |
| T05 | CONTRADICTED | Przejście między reżimami towarowymi według art. 4 ust. 1 zależy od daty kontraktu, nie dostawy. [AM22](https://eli.gov.pl/api/acts/DU/2022/2337/text.html) art. 4 ust. 1; art. 5 | ☐ pending |
| T06 | SUPPORTED | Umowa po zmianie; art. 43a ust. 1 określa zastosowanie nowego rozdziału. [AM22](https://eli.gov.pl/api/acts/DU/2022/2337/text.html) art. 4 ust. 1; art. 5; [SALE22](https://eli.gov.pl/api/acts/DU/2022/2337/text.html) art. 43a ust. 1–2 oraz art. 43d ust. 1–3 ustawy o prawach konsumenta (dodane nowelizacją) | ☐ pending |
| T07 | INSUFFICIENT | Zgłoszenie usterki nie zastępuje daty zawarcia umowy wymaganej przez art. 4 ust. 1. [AM22](https://eli.gov.pl/api/acts/DU/2022/2337/text.html) art. 4 ust. 1; art. 5 | ☐ pending |
| T08 | SUPPORTED | Art. 4 ust. 2 obejmuje starszą umowę cyfrową z dostawą po wejściu w życie. [DIG22](https://eli.gov.pl/api/acts/DU/2022/2337/text.html) art. 4 ust. 2; art. 5 | ☐ pending |
| T09 | CONTRADICTED | Art. 4 ust. 2 wyłącza art. 43p i 43q dla starszych umów. [DIG22](https://eli.gov.pl/api/acts/DU/2022/2337/text.html) art. 4 ust. 2; art. 5 | ☐ pending |
| T10 | INSUFFICIENT | Brak elementu czasowego wymaganego przez art. 4 ust. 2; brak podstaw do jednostronnego rozstrzygnięcia. [DIG22](https://eli.gov.pl/api/acts/DU/2022/2337/text.html) art. 4 ust. 2; art. 5 | ☐ pending |

## Zmiany względem v0.1

Nie zmieniono etykiet. Skorygowano treść 11 przypadków: S05, S06, S07, S08, S09, T04, A02, A07, M05, F03, F04. Zmieniono obowiązkowe dowody dla M01, uzasadnienia T06 i S06 oraz 8 kart źródłowych. Wszelkie wyniki lokalne przelicza się od nowa.

Uwaga: pola verified nie mogą zostać ustawione przez AI w imieniu prawnika. Przegląd dokonany przez autora benchmarku jest wartościowy, ale przed niezależną walidacją potrzebny drugi recenzent.
