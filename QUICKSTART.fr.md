[Windows · Français](docs/fr.md)

[**Installer avec une IA**](https://aihub.centurymin.com/fr/#agent-install)

> Installe AI Hub Community sur ce PC en suivant https://aihub.centurymin.com/ai-install.md. Vérifie le fichier téléchargé et conserve mes données et mes paramètres. Aide-moi à choisir le projet, connecte ce client et vérifie la réponse de passation du serveur MCP local.

La première version vise Windows 11 x64. Windows 10, Windows sur ARM, macOS, Linux et les autres systèmes n’ont pas été validés. Compatibilité non garantie. L’assistance technique est prévue uniquement pour Windows 11 x64.

[**Télécharger pour Windows · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe)

**0.3.1** · Ouvrez AI Hub depuis le menu Démarrer. Pour le supprimer, ouvrez Paramètres → Applications → Applications installées → AI Hub Community → Désinstaller. Les données MyHub sont conservées par défaut.

Depuis la version 0.2.7 pour Windows, AI Hub s’ouvre dans sa propre fenêtre. Cliquez sur × pour quitter. Lorsqu’une mise à jour est prête, vous pouvez l’installer et redémarrer immédiatement ou reporter l’installation.

**[Ouvrir les copies en ligne ↗](https://aihub.centurymin.com/billing/cloud)** · Consultez le dernier résumé sur votre téléphone, même si le PC est éteint. Community inclut un projet et Pro en inclut dix.

Dans Web et mobile de l’application Windows, choisissez les notes, les décisions et la prochaine étape. Vérifiez le contenu, connectez-vous avec Google et saisissez le code à usage unique dans l’application pour envoyer la copie. Utilisez le même compte sur votre téléphone.

Pour les versions 0.2.3 et 0.2.4, fermez AI Hub et installez la mise à jour dans le même dossier. À partir de la version 0.2.5, l’application Windows vérifie les mises à jour signées sur GitHub une fois par jour au démarrage. Ouvrez Pro dans l’application et gardez l’onglet ouvert. Pro se lance automatiquement dès confirmation du paiement.

La première installation nécessite Internet pour télécharger Python et ses dépendances depuis NuGet et PyPI. Ensuite, Community fonctionne hors ligne sans compte.

CLI · Python 3.12

# Prendre en main AI Hub Community

[English](README.md) · [한국어](QUICKSTART.ko.md) · [日本語](QUICKSTART.ja.md) · [简体中文](QUICKSTART.zh-CN.md) · [Español](QUICKSTART.es.md) · [Português (Brasil)](QUICKSTART.pt-BR.md) · [Français](QUICKSTART.fr.md) · [Deutsch](QUICKSTART.de.md)

Un assistant signale que le déploiement est terminé. Il reste pourtant à tester la restauration. Dans cet exemple, vous allez **reporter la mise en production** et vérifier ce que verra la personne qui reprendra le travail.

Utilisez Windows x64 et Python 3.12. Placez une copie du code source dans un nouveau dossier où vous pouvez écrire, puis ouvrez PowerShell dans le dossier qui contient `demo.py`. L’installation peut nécessiter le téléchargement de dépendances. Une fois les dépendances installées, la démonstration fonctionne hors ligne et sans compte de service d’IA.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps .
.\.venv\Scripts\python.exe -I -X utf8 demo.py
```

## Valider la proposition dans le terminal

1. `Review reason:` — Lisez la proposition. Si vous l’acceptez, précisez votre motif, par exemple `Attendons la fin du test de restauration.`, puis appuyez sur Entrée.
2. `Type project ID to confirm:` — Saisissez `atlas` et appuyez sur Entrée. Pour annuler avant la confirmation, utilisez Ctrl+C.

Un autre processus relit la décision validée. Les deux lignes suivantes confirment le report de la mise en production et indiquent la prochaine étape, à savoir le test de restauration.

```text
Approved decision: Hold the release
Next action: Run the recovery test
```

La démonstration ne déploie rien. Chaque exécution crée un dossier dont le nom commence par `handoff-`. Le fichier JSON indiqué à la dernière ligne contient les données d’un seul projet. Pour restaurer l’ensemble des projets, effectuez une sauvegarde complète.

[Connexion MCP, sauvegarde et restauration (en anglais)](OPERATIONS.md)
