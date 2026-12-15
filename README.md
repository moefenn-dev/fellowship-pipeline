# Fellowship Pipeline

**English** | [Français](#version-française)

A Python tool that reads fellowship nomination forms (PDF) and transcribes them into a structured Excel workbook.

> **Status: in progress.** See the roadmap below for what is done.

## Background

During my internship with the Internet Governance Forum (IGF), I had more than 1,000 fellowship nomination forms to transcribe into Excel, and I automated the work. The original code was lost, and this repository is me trying to recreate it. It is a personal project, not an official United Nations tool.

## Scope and assumptions

- **Every input file is assumed to be a digital PDF with selectable text.** This simplifies the project.
- Handwritten and scanned forms are out of scope, so there is no OCR. In the original project, I transcribed the handwritten forms manually.
- All forms are assumed to follow the same 25-section layout.

## Data privacy

Real nomination forms contain confidential personal data. None are included here, and no real data appears in the code or the examples. All sample forms use a recreated layout and invented candidates.

## Planned output

One Excel workbook with a main sheet (one row per candidate) and separate sheets for the sections that repeat: languages, education, residence abroad and employment. A candidate ID links the sheets.

## Roadmap

- [x] 1. Project scope and privacy rules
- [ ] 2. Excel column definitions
- [ ] 3. Sample form and fictional candidates
- [ ] 4. Extraction: identity and contact details
- [ ] 5. Extraction: open questions
- [ ] 6. Extraction: education, residence abroad, employment
- [ ] 7. Extraction: language checkboxes
- [ ] 8. Cleaning and validation, with an error report
- [ ] 9. Excel export and batch processing
- [ ] 10. Test on 1,000 fictional forms and final documentation

## Acknowledgements

My internship with the IGF was a fulfilling experience. Thank you to the team for everything I learned, and thank you to my friend and fellow intern.

---

## Version française

Un outil Python qui lit des formulaires de candidature à des bourses (*fellowships*) en PDF et les transcrit dans un classeur Excel structuré.

> **Statut : en cours.** La feuille de route ci-dessous indique ce qui est terminé.

### Contexte

Pendant mon stage au Forum sur la gouvernance de l'Internet (IGF), j'avais plus de 1 000 formulaires de candidature à transcrire dans Excel, et j'ai automatisé ce travail. Le code d'origine a été perdu, et ce dépôt est ma tentative de le recréer. C'est un projet personnel, et non un outil officiel des Nations Unies.

### Périmètre et hypothèses

- **Tous les fichiers sont supposés être des PDF numériques avec du texte sélectionnable.** Cela simplifie le projet.
- Les formulaires manuscrits ou scannés ne sont pas pris en charge : il n'y a donc pas d'OCR. Dans le projet d'origine, j'ai transcrit les formulaires manuscrits à la main.
- Tous les formulaires sont supposés suivre la même structure en 25 rubriques.

### Confidentialité des données

Les vrais formulaires contiennent des données personnelles confidentielles. Aucun n'est inclus ici, et aucune donnée réelle n'apparaît dans le code ou les exemples. Tous les formulaires d'exemple utilisent une mise en page recréée et des candidats inventés.

### Résultat prévu

Un classeur Excel avec une feuille principale (une ligne par candidat) et des feuilles séparées pour les rubriques répétitives : langues, études, séjours à l'étranger et emplois. Un identifiant candidat relie les feuilles.

### Feuille de route

- [x] 1. Périmètre du projet et règles de confidentialité
- [ ] 2. Définition des colonnes Excel
- [ ] 3. Formulaire d'exemple et candidats fictifs
- [ ] 4. Extraction : identité et coordonnées
- [ ] 5. Extraction : questions ouvertes
- [ ] 6. Extraction : études, séjours à l'étranger, emplois
- [ ] 7. Extraction : cases à cocher des langues
- [ ] 8. Nettoyage et validation, avec un rapport d'erreurs
- [ ] 9. Export Excel et traitement par lots
- [ ] 10. Test sur 1 000 formulaires fictifs et documentation finale

### Remerciements

Mon stage à l'IGF a été une expérience enrichissante. Merci à l'équipe pour tout ce que j'ai appris, et merci à mon ami·e et collègue de stage.
