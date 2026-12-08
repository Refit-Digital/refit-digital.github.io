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
