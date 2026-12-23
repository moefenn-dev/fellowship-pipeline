# Fellowship Pipeline

**English** | [Français](#version-française)

A Python tool that reads fellowship nomination forms (PDF) and transcribes them into a structured Excel workbook.

> **Status: in progress.**

## Background

During my internship with the Internet Governance Forum (IGF), I had more than 1,000 fellowship nomination forms to transcribe into Excel, and I automated the work. The original code was lost, and this repository is me trying to recreate it. It is a personal project, not an official United Nations tool.

## Scope and assumptions

- **Every input file is assumed to be a digital PDF with selectable text.** This simplifies the project.
- Handwritten and scanned forms are out of scope, so there is no OCR. In the original project, I transcribed the handwritten forms manually.
- All forms are assumed to follow the same 25-section layout.

## Data privacy

Real nomination forms contain confidential personal data. None are included here, and no real data appears in the code or the examples. All sample forms use a recreated layout and invented candidates.

## Output

One Excel workbook with a main sheet (one row per candidate) and separate sheets for the sections that repeat: languages, education, residence abroad and employment. A candidate ID links the sheets. An `Issues` sheet lists the answers to check by hand.

The columns are defined in [`columns.py`](columns.py). To create an empty workbook with all the sheets and column titles:

```
pip install -r requirements.txt
python columns.py
```

## Sample forms

The [`samples`](samples) folder holds three sample forms with fictional candidates. Each PDF has a JSON file with the values it contains, which will be used to check the extraction. [`samples.py`](samples.py) creates them, and can also create a large batch for testing:

```
python samples.py              # 3 forms in samples/
python samples.py 1000 data    # 1,000 forms in data/, which is not published
```

## Extraction

[`extract.py`](extract.py) reads a form and finds the answers using the printed labels, such as "4. Nationality". It extracts all 25 sections: identity and contact details, languages, education, residence abroad, employment and the open questions. Language levels are checkboxes, which are drawings rather than text: the code finds the small squares, checks whether they are crossed, and uses their position to know the language, skill and level.

```
python extract.py samples/C0001.pdf
python -m pytest
```

The tests compare the extracted values with the expected values in the JSON files.

## Cleaning and validation

[`validate.py`](validate.py) puts dates in one format (`1982-12-07`, or `2007-09` for a month) and lists the answers that look wrong: missing answers, impossible dates, invalid e-mail addresses or phone numbers, periods that end before they start, and languages with no box or several boxes checked.

Wrong answers are never corrected automatically. They are kept as written and reported, so that a person can check them.

```
python validate.py samples/C0001.pdf
```

## From a folder of forms to Excel

[`pipeline.py`](pipeline.py) runs every step on a whole folder and creates the workbook:

```
python pipeline.py samples                      # creates output/fellowships.xlsx
python pipeline.py my_forms output/june.xlsx    # another folder and file name
```

It reads several forms at the same time. A PDF that cannot be read does not stop the others: it is listed in the `Issues` sheet. For each wrong answer, this sheet gives the exact Excel row to check.

## Acknowledgements

My internship with the IGF was a fulfilling experience. Thank you to the team for everything I learned, and thank you to my friend and fellow intern.

---

## Version française

Un outil Python qui lit des formulaires de candidature à des bourses (*fellowships*) en PDF et les transcrit dans un classeur Excel structuré.

> **Statut : en cours.**

### Contexte

Pendant mon stage au Forum sur la gouvernance de l'Internet (IGF), j'avais plus de 1 000 formulaires de candidature à transcrire dans Excel, et j'ai automatisé ce travail. Le code d'origine a été perdu, et ce dépôt est ma tentative de le recréer. C'est un projet personnel, et non un outil officiel des Nations Unies.

### Périmètre et hypothèses

- **Tous les fichiers sont supposés être des PDF numériques avec du texte sélectionnable.** Cela simplifie le projet.
- Les formulaires manuscrits ou scannés ne sont pas pris en charge : il n'y a donc pas d'OCR. Dans le projet d'origine, j'ai transcrit les formulaires manuscrits à la main.
- Tous les formulaires sont supposés suivre la même structure en 25 rubriques.

### Confidentialité des données

Les vrais formulaires contiennent des données personnelles confidentielles. Aucun n'est inclus ici, et aucune donnée réelle n'apparaît dans le code ou les exemples. Tous les formulaires d'exemple utilisent une mise en page recréée et des candidats inventés.

### Résultat

Un classeur Excel avec une feuille principale (une ligne par candidat) et des feuilles séparées pour les rubriques répétitives : langues, études, séjours à l'étranger et emplois. Un identifiant candidat relie les feuilles. Une feuille `Issues` liste les réponses à vérifier à la main.

Les colonnes sont définies dans [`columns.py`](columns.py). Pour créer un classeur vide avec toutes les feuilles et les titres de colonnes :

```
pip install -r requirements.txt
python columns.py
```

### Formulaires d'exemple

Le dossier [`samples`](samples) contient trois formulaires d'exemple avec des candidats fictifs. Chaque PDF est accompagné d'un fichier JSON avec les valeurs qu'il contient, qui servira à vérifier l'extraction. [`samples.py`](samples.py) les crée, et peut aussi créer un grand lot pour les tests :

```
python samples.py              # 3 formulaires dans samples/
python samples.py 1000 data    # 1 000 formulaires dans data/, qui n'est pas publié
```

### Extraction

[`extract.py`](extract.py) lit un formulaire et trouve les réponses grâce aux intitulés imprimés, comme « 4. Nationality ». Il extrait les 25 rubriques : identité et coordonnées, langues, études, séjours à l'étranger, emplois et questions ouvertes. Les niveaux de langue sont des cases à cocher, c'est-à-dire des dessins et non du texte : le code repère les petits carrés, vérifie s'ils contiennent une croix et utilise leur position pour savoir de quelle langue, compétence et niveau il s'agit.

```
python extract.py samples/C0001.pdf
python -m pytest
```

Les tests comparent les valeurs extraites avec les valeurs attendues des fichiers JSON.

### Nettoyage et validation

[`validate.py`](validate.py) met les dates dans un seul format (`1982-12-07`, ou `2007-09` pour un mois) et liste les réponses qui semblent fausses : réponses manquantes, dates impossibles, adresses e-mail ou numéros de téléphone invalides, périodes qui finissent avant de commencer, et langues sans case cochée ou avec plusieurs cases cochées.

Les réponses fausses ne sont jamais corrigées automatiquement. Elles sont gardées telles quelles et signalées, pour qu'une personne les vérifie.

```
python validate.py samples/C0001.pdf
```

### D'un dossier de formulaires à Excel

[`pipeline.py`](pipeline.py) lance toutes les étapes sur un dossier entier et crée le classeur :

```
python pipeline.py samples                      # crée output/fellowships.xlsx
python pipeline.py my_forms output/june.xlsx    # autre dossier et autre nom de fichier
```

Il lit plusieurs formulaires en même temps. Un PDF illisible n'arrête pas les autres : il est listé dans la feuille `Issues`. Pour chaque réponse fausse, cette feuille donne la ligne Excel exacte à vérifier.

### Remerciements

Mon stage à l'IGF a été une expérience enrichissante. Merci à l'équipe pour tout ce que j'ai appris, et merci à mon ami et collègue de stage.
