![](images/header.png)

<div align = center>
<h2>
	BRKDWN
	<br>
	+-----------------------------------------------------------------------------------------------+
	<br>
	Tartu Ülikooli LTAT.03.001 põhine projekt.
	<br>
	<br>
</h2>
</div>

### PAIGALDAMINE JA KÄIVITAMINE:

### binaarfail (x86-64 Linux)

Lae binaarfail alla [GitHubi väljalaskete](https://github.com/DYESAWW/BRKDWN/releases) hulgast ja käivita see oma Linux masinal.

#

### Virtuaalkeskkond (cross-platform):

#### Kloneerimine:
```bash
git clone https://github.com/DYESAWW/BRKDWN
cd BRKDWN
```
#### Sõltuvuste paigaldamine virtuaal keskkonnas ja põhiprogrammi käivitamine:
```bash
python -m venv .venv
source .venv/bin/activate # Winowsil: .venv\Scripts\activate
pip install .             # paigalda vajalikud sõltuvused
brkdwn                    # virtuaal keskkonnas viitab __main__.py poole
```

### ARENDUSKESKKOND:
Projekt on peaaegu 100% kirjutatud Python programmerimiskeeles. Kasutajaliideseks on `textual` raamistik. Ning `textual` põhist kasutaja liidese välimust kirjeldatakse `.tcss` formaadis. Testid rakendame `pytest` tööriistaga. Andmebaasi jaoks on olemas `sqlite3`.
 
### FEATURES:
- Importeeri oma väljavõtted csv formaadis erinevatest pankadest.
- Pane neid kokku
- Vaata oma üldist sissetulukute ja kulude jaotust.
- Ekspordi kokkuväljavõtet edasiseks haldamiseks csv failina.

### TOETATAVAD PANGAD:
- Swedbank
- LHV
- Revolut

### ARENDAJAD:
- Konstantin Razdolski 🪤🍻
- Ain August Talts 😔

### DEMO:
![](images/demo.png)
