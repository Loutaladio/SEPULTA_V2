# PREMIER MESSAGE — à coller tel quel dans Claude Code

Avant de coller, exécute d'abord `setup.ps1` (voir README ci-dessous), PUIS lance `claude` dans ce dossier, PUIS colle tout ce qui suit en un seul message :

---

Lis d'abord entièrement `docs/Cahier_des_Charges_GI2_2026.pdf` — c'est la source de vérité absolue du projet, ne t'appuie sur aucune autre supposition.

Le logo officiel de l'application est déjà prêt dans `assets/logo/` (fichiers SVG sources + PNG à toutes les tailles + `GUIDE_INTEGRATION_LOGO.md` qui explique où les utiliser). **N'en génère jamais un autre, ne le modifie pas** — utilise ces fichiers tels quels partout où un logo est nécessaire (favicon, écran de login, icônes d'app).

Utilise le skill installé dans `.claude/skills/ui-ux-pro-max/` pour toute décision de design — lis son `SKILL.md` en premier pour comprendre ce qu'il t'impose avant de commencer à coder le moindre écran.

Voici le brief complet du projet, à suivre phase par phase, sans paralléliser :

[COLLE ICI L'INTÉGRALITÉ DU CONTENU DE BRIEF_MAITRE_SEPULTA_V2.md]

---

**Rappel pour toi (humain) avant d'envoyer ce message** : remplace bien la ligne `[COLLE ICI...]` par le contenu réel du fichier `BRIEF_MAITRE_SEPULTA_V2.md` (ouvre-le dans VS Code, sélectionne tout, copie, colle à la place de cette ligne). Ne fais pas juste référence au nom du fichier — Claude Code lira le fichier si tu le lui demandes explicitement aussi, mais coller le texte directement dans le premier message garantit qu'il a tout en tête dès la première réponse.
