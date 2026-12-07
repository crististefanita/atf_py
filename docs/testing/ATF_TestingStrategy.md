# Strategia de testare ATF

## Perimetru

ATF Python verifică un singur contract Practice Shop prin Playwright și Selenium. pytest observă rezultatul nativ. Puntea Java de raportare scrie dovezile Extent originale.

## Alege cel mai mic nivel util

| Nivel | Ce verifică |
| --- | --- |
| Unitar | Configurarea, bugetele cererilor și comparațiile Shop independente pe intrări fixe. |
| Componentă | Acțiunile, traficul și capturile prin furnizorul real, pe un fixture local. |
| Integrare | Transportul de raportare și reconcilierea raportului Extent original cu dovezile native pytest. |
| E2E | Catalogul și cele cinci achiziții într-o calificare per motor, pe Shop-ul configurat. |

Folosește [harta verificărilor și selectorii](README.md). Selecția implicită rulează fără browser. Componentele din browser și calificarea Shop-ului public se selectează explicit.

Vezi [ghidul de testare](ATF_TestingGuide.md) pentru matrice și comenzi.

## Interpretează și păstrează dovezile

Corelează rezultatul nativ, HTML-ul Extent original și auditul Java din aceeași rulare. Păstrează commitul producătorului și profilul browserului.

RAG poate relua dovezile păstrate și respinge modificarea lor. Calificarea originală deține verdictul.

[Contractul de raportare](../Reporting.md) · [Rapoartele păstrate](../../artifacts/reports/README.md)
