# AI Hub Community · Français

[**Installer avec une IA**](https://aihub.centurymin.com/fr/#agent-install)

> Installe AI Hub Community sur ce PC en suivant https://aihub.centurymin.com/ai-install.md. Vérifie le fichier téléchargé et conserve mes données et mes paramètres. Aide-moi à choisir le projet, connecte ce client et vérifie la réponse de passation du serveur MCP local.

[**Télécharger pour Windows · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe) · [**Démarrer à partir du code source**](../QUICKSTART.fr.md)

**0.3.1** · Ouvrez AI Hub depuis le menu Démarrer. Pour le supprimer, ouvrez Paramètres → Applications → Applications installées → AI Hub Community → Désinstaller. Les données MyHub sont conservées par défaut.

Depuis la version 0.2.7 pour Windows, AI Hub s’ouvre dans sa propre fenêtre. Cliquez sur × pour quitter. Lorsqu’une mise à jour est prête, vous pouvez l’installer et redémarrer immédiatement ou reporter l’installation.

**[Ouvrir les copies en ligne ↗](https://aihub.centurymin.com/billing/cloud)** · Consultez le dernier résumé sur votre téléphone, même si le PC est éteint. Community inclut un projet et Pro en inclut dix.

Dans Web et mobile de l’application Windows, choisissez les notes, les décisions et la prochaine étape. Vérifiez le contenu, connectez-vous avec Google et saisissez le code à usage unique dans l’application pour envoyer la copie. Utilisez le même compte sur votre téléphone.

Pour les versions 0.2.3 et 0.2.4, fermez AI Hub et installez la mise à jour dans le même dossier. À partir de la version 0.2.5, l’application Windows vérifie les mises à jour signées sur GitHub une fois par jour au démarrage. Ouvrez Pro dans l’application et gardez l’onglet ouvert. Pro se lance automatiquement dès confirmation du paiement.

SHA256SUMS concerne uniquement le fichier EXE distinct. Pour vérifier le ZIP du code source, utilisez la somme de contrôle fournie séparément avec l’archive.

[English](en.md) · [한국어](ko.md) · [日本語](ja.md) · [简体中文](zh-CN.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Português do Brasil](pt-BR.md)

## Téléchargement et configuration requise

La première version vise Windows 11 x64. Windows 10, Windows sur ARM, macOS, Linux et les autres systèmes n’ont pas été validés. Compatibilité non garantie. L’assistance technique est prévue uniquement pour Windows 11 x64.

### Télécharger pour Windows

`AIHub-Community.exe` · [EXE SHA-256](../SHA256SUMS) · ≥ 1 GiB · .NET Framework 4.8 · Edge / Chrome

Version préliminaire non signée. Vérifiez la somme de contrôle avant l’installation.

## Installation

La première installation nécessite Internet pour télécharger Python et ses dépendances depuis NuGet et PyPI. Ensuite, Community fonctionne hors ligne sans compte. Choisissez un dossier local privé. Aucun droit administrateur requis. Les raccourcis sont facultatifs.

**Installer** → **Ouvrir AI Hub** → Nouveau projet → Première note → Connexions IA

Options d’installation · Parcourir / Raccourci sur le bureau · Passer le guide · Premiers pas

![Installation](images/setup-fr.png)

## Exemple en cinq minutes

**Ouvrir l’exemple** → **Révision** → **Approuver** / **Refuser**

Lisez la proposition, motivez votre choix puis confirmez. Vérifiez la décision sur la page d’accueil. Aucun compte requis.

![Exemple · Préparer la sortie](images/home-fr.png)

## Connexion à une IA · MCP

Installez séparément le client de votre choix. Ouvrez le profil du projet et demandez un résumé de passation. Créez des profils dédiés au projet sans changer les réglages par défaut.

**Connexions IA** → **Configurer** → **Ouvrir Codex** / **Ouvrir Claude Code** → Copier la question → Relancer le diagnostic

La session et les réglages CLI existants peuvent être utilisés. Les paramètres globaux restent intacts.

**Web et mobile** · ChatGPT ne se connecte pas automatiquement. Envoyez les notes choisies, puis ajoutez cette URL MCP via OAuth dans une application compatible. https://mcp.centurymin.com/mcp

Le test local ne vous connecte pas. Les applications peuvent transmettre des données et entraîner des frais.

## Sauvegarde et restauration

**Sauvegarde et restauration** → **Sauvegarder maintenant** → **Restaurer une copie**

Sauvegardez entrées, décisions et révisions. La restauration crée une copie et conserve l’original. Vérifiez que la copie est active et rouvrez les sessions avec son profil. Conservez une sauvegarde en lieu sûr sur un autre disque.

`MyHub/data` · `MyHub/recovered-*` · `MyHub/connections`

## Confidentialité

Les données restent dans MyHub. Aucune statistique d’utilisation n’est envoyée. Vérifiez les données partagées avec votre outil d’IA. Le test local ne vous connecte pas. Les applications peuvent transmettre des données et entraîner des frais.

## Questions fréquentes et dépannage

Puis-je travailler hors ligne ? Oui. En cas d’échec, fermez les sessions, vérifiez les droits d’écriture et réessayez au même endroit. Sauvegardez avant la mise à jour.

- **Installer ou réparer** — Vérifiez les droits d’écriture et l’espace disponible, puis réessayez. Conservez MyHub.
- **Récupérer une mise à jour interrompue** — Les données et sauvegardes de MyHub seront conservées. Fermez AI Hub et les applications connectées.
- **Désinstaller** — AI Hub se ferme automatiquement. Les données, sauvegardes et réglages MCP restent dans MyHub. L’abonnement reste actif.

La première version vise Windows 11 x64. Windows 10, Windows sur ARM, macOS, Linux et les autres systèmes n’ont pas été validés. Compatibilité non garantie. L’assistance technique est prévue uniquement pour Windows 11 x64.

## Notes de version · 0.2.5

Huit langues, validation locale et aperçu du programme d’installation Windows.

La première version vise Windows 11 x64. Windows 10, Windows sur ARM, macOS, Linux et les autres systèmes n’ont pas été validés. Compatibilité non garantie. L’assistance technique est prévue uniquement pour Windows 11 x64.

[Restauration hors ligne de la version installée (en anglais)](../SUPPORT.md#windows-offline-recovery)

[Community / Pro](EDITIONS.md) · [CLI](../OPERATIONS.md)


### Ouvrir les copies en ligne · 0.2.6

Seuls l’identifiant du projet, la version et les textes sélectionnés sont envoyés manuellement. Le serveur peut les déchiffrer. L’accès expire après 30 jours. Les copies expirées sont supprimées toutes les 30 minutes. L’IA connectée peut lire les nouvelles copies pendant sept jours maximum après autorisation. Révoquer l’accès ou supprimer la copie ne modifie pas le projet local. Excluez les données confidentielles.

MCP (OAuth) · https://mcp.centurymin.com/mcp · handoff / search
