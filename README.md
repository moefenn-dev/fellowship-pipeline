# Fellowship Pipeline

**English** | [Français](#version-française)

A Python tool that reads fellowship nomination forms (PDF) and transcribes them into a structured Excel workbook.

## Background

During my internship with the Internet Governance Forum (IGF), I had more than 1,000 fellowship nomination forms to transcribe into Excel, and I automated the work. The original code was lost, and this repository is me trying to recreate it. It is a personal project, not an official United Nations tool.

## Quick start

Tested with Python 3.11 on Windows.

```
pip install -r requirements.txt
python pipeline.py samples                      # creates output/fellowships.xlsx
python pipeline.py my_forms output/june.xlsx    # another folder and file name
```

## Output

One Excel workbook with a main sheet (one row per candidate) and separate sheets for the sections that repeat: languages, education, residence abroad and employment. A candidate ID links the sheets. An `Issues` sheet lists the answers to check by hand.

## How it works

| File | Role |
|---|---|
| [`extract.py`](extract.py) | Reads a PDF and finds the answers |
| [`validate.py`](validate.py) | Puts dates in one format and lists the answers that look wrong |
| [`pipeline.py`](pipeline.py) | Runs every step on a whole folder and creates the workbook |
| [`columns.py`](columns.py) | Defines the Excel sheets and columns |
| [`samples.py`](samples.py) | Creates forms with fictional candidates |
| [`evaluate.py`](evaluate.py) | Measures the accuracy on new fictional forms |

**Answers.** The code finds the printed labels, such as "4. Nationality", and keeps the text up to the next label.

**Checkboxes.** Language levels are drawings, not text. The code finds the small squares, checks whether they are crossed, and uses their position to know the language, skill and level.

**Wrong answers.** Missing answers, impossible dates, invalid e-mail addresses or periods that end before they start are never corrected automatically. They are kept as written and listed in the `Issues` sheet with their Excel row, so that a person can check them. A PDF that cannot be read is listed there too, and does not stop the others.

## Results

Measured on 1,000 fictional forms that were not used to write the code. One form out of ten contains a deliberate mistake.

| Measure | Result |
|---|---|
| Correct Excel boxes | 84,790 of 84,790 (100%) |
| Mistakes reported | 100 of 100 |
| False alarms | 0 |
| Time | About 2 minutes on a personal computer |

These forms all share one clean layout. Real forms vary more, so the accuracy on them would probably be lower.

```
python evaluate.py     # measure again
python -m pytest       # run the tests
```

## Scope and assumptions

- **Every input file is assumed to be a digital PDF with selectable text.** This simplifies the project.
- Handwritten and scanned forms are out of scope, so there is no OCR. In the original project, I transcribed the handwritten forms manually.
- All forms are assumed to follow the same 25-section layout.

## Data privacy

Real nomination forms contain confidential personal data. None are included here, and no real data appears in the code or the examples. All sample forms use a recreated layout and invented candidates.

The three forms in [`samples`](samples) come with a JSON file that holds the expected values.

## Acknowledgements

My internship with the IGF was a fulfilling experience. Thank you to the team for everything I learned, and thank you to my friend and fellow intern.

---

## Version française

Un outil Python qui lit des formulaires de candidature à des bourses (*fellowships*) en PDF et les transcrit dans un classeur Excel structuré.

### Contexte

Pendant mon stage au Forum sur la gouvernance de l'Internet (IGF), j'avais plus de 1 000 formulaires de candidature à transcrire dans Excel, et j'ai automatisé ce travail. Le code d'origine a été perdu, et ce dépôt est ma tentative de le recréer. C'est un projet personnel, et non un outil officiel des Nations Unies.

### Démarrage rapide

Testé avec Python 3.11 sous Windows.

```
pip install -r requirements.txt
python pipeline.py samples                      # crée output/fellowships.xlsx
python pipeline.py my_forms output/june.xlsx    # autre dossier et autre nom de fichier
```

### Résultat

Un classeur Excel avec une feuille principale (une ligne par candidat) et des feuilles séparées pour les rubriques répétitives : langues, études, séjours à l'étranger et emplois. Un identifiant candidat relie les feuilles. Une feuille `Issues` liste les réponses à vérifier à la main.

### Fonctionnement

| Fichier | Rôle |
|---|---|
| [`extract.py`](extract.py) | Lit un PDF et trouve les réponses |
| [`validate.py`](validate.py) | Met les dates dans un seul format et liste les réponses qui semblent fausses |
| [`pipeline.py`](pipeline.py) | Lance toutes les étapes sur un dossier entier et crée le classeur |
| [`columns.py`](columns.py) | Définit les feuilles et les colonnes Excel |
| [`samples.py`](samples.py) | Crée des formulaires avec des candidats fictifs |
| [`evaluate.py`](evaluate.py) | Mesure la précision sur de nouveaux formulaires fictifs |

**Réponses.** Le code repère les intitulés imprimés, comme « 4. Nationality », et garde le texte jusqu'à l'intitulé suivant.

**Cases à cocher.** Les niveaux de langue sont des dessins, pas du texte. Le code repère les petits carrés, vérifie s'ils contiennent une croix et utilise leur position pour connaître la langue, la compétence et le niveau.

**Réponses fausses.** Les réponses manquantes, les dates impossibles, les adresses e-mail invalides ou les périodes qui finissent avant de commencer ne sont jamais corrigées automatiquement. Elles sont gardées telles quelles et listées dans la feuille `Issues` avec leur ligne Excel, pour qu'une personne les vérifie. Un PDF illisible y est aussi listé, et n'arrête pas les autres.

### Résultats mesurés

Mesures faites sur 1 000 formulaires fictifs qui n'ont pas servi à écrire le code. Un formulaire sur dix contient une erreur volontaire.

| Mesure | Résultat |
|---|---|
| Cases Excel correctes | 84 790 sur 84 790 (100 %) |
| Erreurs signalées | 100 sur 100 |
| Fausses alertes | 0 |
| Durée | Environ 2 minutes sur un PC personnel |

Ces formulaires ont tous la même mise en page, bien nette. Les vrais formulaires varient davantage : la précision y serait probablement plus faible.

```
python evaluate.py     # refaire la mesure
python -m pytest       # lancer les tests
```

### Périmètre et hypothèses

- **Tous les fichiers sont supposés être des PDF numériques avec du texte sélectionnable.** Cela simplifie le projet.
- Les formulaires manuscrits ou scannés ne sont pas pris en charge : il n'y a donc pas d'OCR. Dans le projet d'origine, j'ai transcrit les formulaires manuscrits à la main.
- Tous les formulaires sont supposés suivre la même structure en 25 rubriques.

### Confidentialité des données

Les vrais formulaires contiennent des données personnelles confidentielles. Aucun n'est inclus ici, et aucune donnée réelle n'apparaît dans le code ou les exemples. Tous les formulaires d'exemple utilisent une mise en page recréée et des candidats inventés.

Les trois formulaires du dossier [`samples`](samples) sont accompagnés d'un fichier JSON qui contient les valeurs attendues.

### Remerciements

Mon stage à l'IGF a été une expérience enrichissante. Merci à l'équipe pour tout ce que j'ai appris, et merci à mon ami et collègue de stage.
