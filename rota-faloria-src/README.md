# Turni Faloria: come aggiornare

Pagina: https://refit-digital.github.io/rota-faloria/ (cartella `rota-faloria/`, cifrata con un PIN).
Il PIN NON e in questo repository: chiedilo a Franco. Qui non ci sono dati, solo il codice.

## Aggiornare i turni
1. `ROTA_PIN=<pin> python3 decrypt.py > /tmp/rota.json`  (scarica e decifra i dati dalla pagina online)
2. Modifica `/tmp/rota.json`. Struttura: `days` = 125 date ISO (1 dic 2026 - 4 apr 2027); `people` = lista di
   `{id,name,role,s,tel}`; `s` ha un elemento per giorno: `null` (senza turno) oppure `[codice, ore, nota?, orario?]`.
   Codici: M ML P PL G R, altri (VETT VIS VT1-4 FORM DPI CORSO MACC MANDRES CORTINA FALORIA CS SCS D) = "Altro".
   Ruoli: cs, mac, vet, sta. `ft` = numero WhatsApp di Franco per "Suggerisci un cambiamento".
3. `ROTA_PIN=<pin> python3 build_site.py /tmp/rota.json ../rota-faloria/index.html`
4. Commit e push su main. Non salvare mai rota.json nel repository (repo pubblico).
5. Verifica la pagina online: senza PIN deve mostrare solo la schermata di accesso.

La nota "Aggiornamento del ..." e i confini tra i fogli sono in `template.html` (funzione `source(k)`).
Dipendenza: `pip install cryptography`.

## Regole sugli orari (da Franco)
Orari standard: M 07:30-14:00, ML 07:30-17:30, P 13:00-19:30, PL 17:00-02:00.
Il turno ML finisce 30 minuti dopo l'inizio del PL. Quindi se una nota di servizio anticipa l'inizio del PL di un
certo tempo, anche la fine del ML si anticipa dello stesso tempo (esempio 12 dicembre: PL dalle 16:00, ML 06:30-16:30,
10 ore). Applicare questa logica a tutte le note future, anche se le ore scritte sul foglio sono diverse.
Gli orari cambiati hanno nota "Orario cambiato: nota di servizio" e l'orario esatto nel quarto elemento della cella.

## Dopo ogni aggiornamento (da Franco)
Nella risposta dire sempre a Franco se è cambiato qualcosa nei suoi turni (nel foglio è "Siorpais", id `francesco-siorpais`),
confrontando i dati prima e dopo; se non è cambiato niente, dirlo comunque in una riga.

## Meteo nelle pagine dei giorni
`meteo.py`, eseguito ogni 30 minuti da `.github/workflows/meteo-faloria.yml` (un giro lungo di circa 5 ore, sostituito dal cron orario), scrive `rota-faloria/meteo.json` da ARPAV:
misure della stazione Faloria (0047, 2235 m) e previsione Dolomiti Meteo a 2000 m. Non usare MET Norway: il
27/12/2026 alle 07:00 dava -6 con 5 gradi misurati. La pagina legge il file dallo stesso sito: nessun contatto con terzi.
Il bot fa commit su main: prima di modificare la pagina fare `git pull`.
