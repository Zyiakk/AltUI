# AltUI – panneau de garde-robe et d'apparence

Version française de la description de la [fiche du Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3802875867). La [version anglaise](description.en.md) fait foi ; la page du Workshop elle-même n'en montre qu'un résumé.

La garde-robe du jeu donne à chaque auteur de mod son propre onglet : avec quelques mods de vêtements, un même type de pièce se retrouve éparpillé sur une douzaine d'onglets, sans aucun moyen de chercher. AltUI range chaque pièce du jeu et de tous les mods installés dans **une liste par emplacement** (hauts, jupes, chaussures, …), avec recherche, filtres, favoris et masquage – et réunit coiffure, maquillage, corps et tenues dans le même panneau. Il s'ouvre n'importe où dans un niveau avec **B** ; plus besoin d'aller à la garde-robe ou au miroir.

Aussi sur [Nexus Mods](https://www.nexusmods.com/thekillingantidote/mods/988) (les deux fichiers dans une seule archive). C'est le même mod – choisissez une source, pas les deux.

> ⚠️ **Attention :** conçu pour la version 0.6.x du jeu. Une mise à jour du jeu qui modifie les tables de vêtements / de maquillage ou le gestionnaire de caméra peut casser le mod. Au démarrage, AltUI vérifie les tables du jeu et, si elles ont changé, avertit avant de toucher à quoi que ce soit.

## ⚠ Installation – à lire d'abord

L'abonnement installe le mod lui-même, **AltUI.pak**. Un fichier de plus doit le démarrer, et le Workshop ne peut pas le placer pour vous, car il va dans un dossier du jeu auquel le Workshop ne touche pas. Sans lui, **B ne fait rien**. Deux façons de faire – choisissez-en une ; les deux ensemble fonctionnent aussi.

**1. Avec le Blueprint Loader (AltUI ne remplace rien du jeu)**

1. Abonnez-vous à cet élément.
2. Récupérez **TKA_BlueprintLoader.pak** sur https://www.nexusmods.com/thekillingantidote/mods/994
3. Copiez-le dans
   `Steam\steamapps\common\TheKillingAntidote\TheKillingAntidote\Content\Paks\~mods\`
   Créez le dossier **~mods** s'il n'existe pas (le nom commence par un tilde). Le nom du dossier du jeu apparaît deux fois dans le chemin – c'est normal.
4. Lancez le jeu, appuyez sur B dans un niveau.

AltUI contient une table que le loader lit, et le loader démarre le panneau à partir d'elle. Le même loader démarre tout autre mod qui fournit une telle table : c'est donc la voie à suivre si vous en utilisez plusieurs.

**Mise à jour depuis un ancien AltUI : s'il reste un AltUI_Hook_P.pak dans ~mods, supprimez-le. Le hook s'approprie la classe du gestionnaire de caméra, et un hook antérieur à 1.5.0 ne démarre pas le loader – le panneau s'ouvrirait sans que la vue se décale, et les mods conçus pour le loader resteraient inactifs.**

**2. Avec le pak hook (un seul fichier, de la release AltUI)**

1. Abonnez-vous à cet élément.
2. Téléchargez **AltUI_Hook_P.pak** : https://github.com/Zyiakk/AltUI/releases/latest/download/AltUI_Hook_P.pak
3. Copiez-le dans le même dossier *~mods* que ci-dessus.
4. Lancez le jeu, appuyez sur B dans un niveau.

Le hook remplace *TKA_PlayerCameraManager* et démarre le panneau depuis là. Tout mod qui remplace le même blueprint entre en conflit avec lui – le Blueprint Loader en fait partie, et cette paire est l'exception : avec les deux installés, le hook prend la classe et démarre lui-même les mods conçus pour le loader, avec un loader à lui qui lit les mêmes tables mais charge en arrière-plan. Le jeu ne se fige plus pendant que chaque mod installé est passé en revue ; en contrepartie, ces mods apparaissent un instant après le chargement d'un niveau ou du menu principal, au lieu de tout de suite. Gardez le Blueprint Loader installé – ces mods reposent sur lui. Si vous voulez qu'ils se chargent tout de suite, utilisez le Blueprint Loader sans le hook.

**« Je suis abonné mais B ne fait rien »** → rien n'a démarré le panneau : soit le second fichier manque, soit il se trouve dans *Mods* ou dans le dossier du Workshop au lieu de *Content\Paks\~mods*.

## Ce qu'il fait

* **Menu rapide** – maintenez **4** (modifiable) et une roue s'ouvre avec ce que vous utilisez le plus : caméra libre, mode photo, une tenue, un look, un visage ou un préréglage enregistré, une pose favorite, un onglet et des actions d'autres mods. Jusqu'à 32 éléments, choisis et ordonnés dans l'onglet Actions ; relâchez sur l'un d'eux pour le lancer. Un clic droit sur une tuile, un onglet ou l'entrée d'un mod l'ajoute à la roue ou l'en retire. Aussi : ralenti, arrêt du temps, masquer Jodi et ordres aux compagnons. Chaque élément peut aussi recevoir sa propre touche (Touches personnelles).
* **Vêtements** – chaque pièce du jeu et de vos mods, une liste par emplacement, avec recherche, filtres, favoris et masquage. Curseur de dégâts dans le menu contextuel ; une couleur par emplacement de matériau, bijoux compris, gardée par sauvegarde. Tiroirs : vos propres collections de pièces, en onglets au-dessus de la liste. « Garder » garde une pièce que vous avez mise vous-même à travers looks et tenues. Échange de matériau : clic droit sur une pièce portée › « Matériau… » met le matériau de n'importe quelle autre pièce (aussi des mods) sur l'un de ses emplacements ; conservé par sauvegarde, il suit les looks, les tenues et les fichiers partagés. Transparent : clic droit sur une pièce portée › « Transparent » laisse voir la peau à travers le tissu tandis que le motif reste (un curseur jusqu'à 95 %) ; « Motif opaque » garde imprimés et écussons opaques ; pour toute la pièce ou par emplacement de matériau, et cela suit les looks, les tenues et les fichiers partagés. « Emplacement › » déplace une pièce vers un autre emplacement – par exemple une veste qu'un mod a rangée comme chemise – et « La porter aussi dans cet emplacement » la fait porter là aussi ; ces déplacements se partagent sous forme de script. Sur demande, les dégâts des vêtements persistent entre les niveaux. Les tiroirs et les groupes peuvent être désactivés (Paramètres › Groupes).
* **Tenues · Looks** – les tenues du jeu avec des noms, et des looks complets (vêtements avec couleurs, coiffure, maquillage, yeux, peau, corps, visage) enregistrés avec une photo prise en jeu – de face, ou d'où vous voulez avec la caméra libre. Un look peut apparaître comme compagnon, PNJ, ennemi ou ragdoll. « Copie nettoyée » laisse de côté ce qui n'est plus installé. Une tenue enregistrée dans AltUI garde les couleurs de chaque canal de couleur. Looks, tenues, visages et préréglages se partagent sous forme de texte à copier-coller. Sur demande, un look garde les dégâts de ses pièces et les remet.
* **Sac à dos · Coiffure · Apparence** – ce que Jodi porte et transporte ; coiffures et couleurs de cheveux ; peau, maquillage et yeux, chacun teintable. Coiffures favorites en haut. Mutation : l'apparence mutée de Jodi dans l'histoire, par parties – couleur de peau, veines lumineuses, veines, yeux – ou le look de l'histoire au complet. Recherche de coiffures par nom, mod ou fichier pak. « Nettoyer Jodi » lui enlève le sang, « Sécher Jodi » sèche sa peau et ses cheveux ; aussi depuis le menu rapide ou avec une touche dédiée.
* **Inventaire** – les objets de Jodi et l'Hyper coffre de stockage l'un sous l'autre : un clic déplace un objet ; clic droit pour utiliser, examiner, jeter ou décharger ; tout passe par les fonctions du jeu. En option : un catalogue « Tous les objets ». Un curseur choisit n'importe quelle quantité d'une pile ; avant que de très nombreux objets ne tombent au sol, un avertissement demande d'abord. La Main invisible du jeu est dans le catalogue : dans le sac à dos, elle apporte à Jodi les objets proches ; dans les Paramètres, elle peut avoir sa propre portée et ramasser plus d'objets par tour. « Toujours équiper automatiquement » sur un objet le remet dans le sac à dos après chaque chargement de niveau, jusqu'à la quantité marquée. Une arme marquée revient avec les accessoires qu'elle avait au marquage.
* **Morphologie** – curseurs poitrine / taille, un sélecteur pour les mods de corps convertis, des curseurs d'échelle des os par corps. Pour la poitrine et les fesses : rebond, angle et largeur des hanches. Préréglages par corps, avec photo.
* **Visage** – l'expression, le regard et la bouche de Jodi en curseurs ; le visage tient pendant les poses et la danse ; visages enregistrés avec une photo, leurs valeurs sous « Voir le contenu ». « Yeux fermés » avec les corps convertis.
* **Armes** – un modèle, un skin et un son de tir par arme, armes de mêlée comprises, côte à côte depuis tous les mods d'armes, avec une image rendue sur chaque tuile ; un clic sur un son le joue. Accessoires par emplacement (viseur, canon, poignée, chargeur) depuis le sac à dos ou le coffre. Les versions propres des peintures du jeu qu'apporte un mod de modèle sont là aussi.
* **Poses** – chaque animation d'action du jeu et des mods de poses, triées en debout, assise et allongée. « Répéter les poses » pour les poses qui se terminent d'elles-mêmes. Poses personnalisées : une pose donnée à une copie de Jodi dans l'onglet Ragdolls peut être jouée par Jodi elle-même (Posture › Custom ; il faut un corps converti) et se partage comme les looks. Les playlists jouent les poses l'une après l'autre, en boucle, chacune le temps que vous choisissez. Le son d'une pose peut être coupé.
* **Mods** – les réglages des autres mods qui s'y enregistrent : interrupteurs, curseurs, nombres, choix, couleurs, champs de texte, lignes d'info, touches et boutons. Les nombres peuvent être tapés au clavier. Des préréglages par page : les réglages enregistrés avec une photo, appliqués d'un clic, et pour chaque valeur vous choisissez ce qu'un préréglage applique ; dans le menu rapide ou sur une touche personnelle. Les mods peuvent fournir leurs propres préréglages ; ceux-ci peuvent être masqués. Affiché seulement quand un tel mod est installé. Les mods peuvent répartir leur page en onglets et en sections repliables. Une page peut avoir un champ de recherche sur tous ses onglets et un en-tête fixe qui reste en place pendant que le reste défile.
* **Paramètres** – rangés en catégories choisies dans une liste à gauche : touche du panneau, langue, couleurs (les thèmes peuvent être enregistrés sous un nom), une barre d'onglets avec icônes, texte ou les deux, et la taille des tuiles, réglable à part pour les tenues et les looks. Plusieurs pièces peuvent partager un emplacement (chaussettes hautes sur collants). Les onglets inutiles peuvent être désactivés. Une caméra libre sans collision et à n'importe quelle distance ; « Aucun avis » masque les avis d'AltUI et du jeu. Une lumière de caméra (bouton rond à côté du panneau) éclaire ce que voit la caméra, avec couleur et luminosité.
* **Thème** – couleurs avec leur opacité, une image de fond derrière le panneau (remplir, ajuster, étirer ou en mosaïque, alignée, avec teinte, sépia et inversion, opacité propre) et une image pour les tuiles et les onglets aux coins arrondis ; images d'AltUI – dont des papiers cartonnés blanc cassé – ou les vôtres ; les thèmes enregistrés sous un nom gardent tout cela. Aperçus sur les puces d'image si tu le souhaites.
* **Actions** – les réglages du menu rapide, sortis des Paramètres : les éléments de la roue, les touches personnelles et chaque élément par groupe, avec une recherche.
* **Gestion** – vos propres noms affichés pour les mods, les groupes et les pièces. Comme dans Vêtements, des puces filtrent la liste par mod ou par groupe, et un champ de recherche réduit les puces. Utilisation : quels mods sont utilisés et où (tenues, looks, compagnons, favoris…), et lesquels ne le sont pas – pour voir ce qui peut partir. Partage : tout ce qui est enregistré sur une page, les éléments cochés exportés en un seul texte ; à l'import, AltUI indique d'abord les mods manquants.
* **Ragdolls** – des copies de Jodi, des zombies et des humains comme figures avec physique : les placer, les poser articulation par articulation, les figer ou les laisser tomber ; les poses par type de figure et des scènes entières par niveau sont enregistrées. Pendant le glisser, un clic droit fige une partie en l'air, comme le pistolet physique ; des sphères aux articulations montrent où saisir une figure. Un mode ragdoll les déplace sans le panneau. Le mercenaire aussi, fusil en main. Un membre sous une articulation mobile tourne par un glisser avec le clic droit. Doigts et yeux : poser les articulations des doigts, orienter le regard, ouvrir et fermer les paupières, poses de main pour chaque main. Les ragdolls peuvent être rendus attaquables par les zombies. Anneaux de rotation : glisser avec le bouton gauche sur l'un des trois anneaux de couleur tourne un membre autour de ce seul axe.
* **Compagnons** – les looks deviennent des compagnons qui marchent et combattent avec Jodi, ou des PNJ qui restent sur place : ordres, objets et armes à donner, vêtements qui s'abîment comme ceux des PNJ du jeu. Gardés dans leur propre fichier, jamais dans la sauvegarde du jeu. Chaque figure porte le maquillage de son look et a une voix. « Tous les compagnons : venez ici » depuis le menu rapide. Munitions infinies par figure ; Jason, de l'histoire, rejoint les compagnons avec son Glock. Un interrupteur « attaquable » décide si les zombies s'en prennent à une figure. Le menu rapide met la figure que vous regardez dans l'une de vos poses favorites. « Restaurer la tenue (sans kit de couture) » rhabille une figure avec la tenue de son look, chaque pièce comme neuve, y compris celles arrachées. Véhicules d'autres mods : choisis par compagnon dans le menu de la roue dentée (« Véhicule › ») ; quand Jodi monte dans un véhicule, ses compagnons appellent le leur, la suivent et atterrissent quand elle descend.
* **Ennemis** – des zombies hostiles de toutes sortes qui apparaissent devant Jodi : nombre, distance et comportement (traquer, guetter ou passif) ; retirer, tuer, tous passifs / actifs, une ligne par ennemi vivant avec ses propres liens. Un look peut aussi apparaître comme ennemi : il porte le look et traque Jodi et ses compagnons au pistolet. D'autres mods peuvent ajouter leurs propres ennemis sous forme de tuiles.
* **Codex** – le manuel d'AltUI dans les sept langues, l'encyclopédie du jeu et les serrures à code du niveau actuel ; chaque code reste caché jusqu'au clic.
* **Télé** – dans le bureau de Jodi, les vidéos de la télé sous forme de liste : « Lire » lance une vidéo, celle en cours est mise en évidence, et on peut l'allumer ou l'éteindre ; vos propres .mp4 dans `Videos/TV/` apparaissent aussi. Des playlists de vidéos dans une barre latérale, que la télé parcourt d'elle-même ; reculer et avancer, « Répéter le titre » et un curseur de volume jusqu'à 200 %.
* **Navigation** – les lits du niveau où Jodi peut sauvegarder, le plus proche d'abord : se téléporter à côté de l'un d'eux, et les compagnons suivent. Voler / Atterrir, avec un curseur de vitesse ; aussi dans le menu rapide. Une carte du niveau, faite d'images prises d'en haut pendant que Jodi marche, par étage : zoom, glisser, clic sur un point pour s'y téléporter ; repères pour les lits, distributeurs, compagnons, personnes et zombies avec une légende ; trois styles, plein écran, et une mini-carte dans un coin de l'écran (carrée ou ronde). La carte est éteinte jusqu'à ce que vous l'activiez (« Activer la carte » dans l'onglet Navigation, ou Paramètres › Carte), car elle demande de la mémoire vidéo en plus. La mini-carte se masque en caméra libre, en mode photo et en mode ragdoll (désactivable).
* **Objets** – modèles du jeu, armes et accessoires de mods placés dans le monde, avec des images prises par AltUI : glisser, tourner, soulever, redimensionner, avec ou sans physique ; les positions par modèle et les scènes entières par niveau sont enregistrées. Les anneaux de rotation tournent un objet autour d'un axe à la fois.
* **Déplacement** – vitesse de marche et de course propre à Jodi (50–200 %), dans Paramètres. Ralenti avec sa propre vitesse. Comment Jodi se tient : six autres animations d'attente du jeu, des mods d'attente ou une pose comme attente. Des mods de marche et de course (convertis avec walkpak.pyz) en puces à côté des styles de marche et de course intégrés.
* Annuler / rétablir (5 étapes), infobulles indiquant de quel mod vient une pièce.

Langues : anglais, allemand, chinois, russe, espagnol, polonais, français (détectée automatiquement, modifiable dans les Paramètres).

## Commandes

* **B** – ouvrir / fermer (modifiable dans les Paramètres). **Échap** ferme.
* **4** – maintenir pour le menu rapide (modifiable dans les Paramètres) ; relâchez sur un élément pour le lancer, ou au centre pour ne rien faire.
* **B dans le menu principal** – un petit menu : les scènes du menu, la scène de chargement, la caméra suivante et masquer le menu du jeu.
* Clic gauche – choisir / porter / appliquer. Clic droit – menu contextuel. Molette – défiler.
* **Molette en jeu** (panneau fermé) – la caméra plus près ou plus loin ; « Hauteur de la caméra (molette) » dans le menu rapide la monte ou la descend à la place.

## Mods de corps

Les paks qui remplacent le corps écrasent tous le même fichier du jeu, donc un seul peut être actif. Un petit convertisseur transforme un remplaçant en pak de mod ordinaire qui garde le maillage sous son propre chemin ; autant de corps convertis que vous voulez peuvent être installés côte à côte et apparaissent comme puces dans l'onglet Morphologie.

Guide (Windows, Linux) : [BODY_MODS.md](https://github.com/Zyiakk/AltUI/blob/main/BODY_MODS.md) · bodypak.pyz : https://github.com/Zyiakk/AltUI/releases/latest/download/bodypak.pyz

## Mods d'attente

Les mods d'attente remplacent l'animation de Jodi debout, donc un seul peut être actif. **idlepak.pyz** (dans la version publiée ; Python 3.8+, aucun paquet) transforme un tel remplacement en pak de mod à part : l'attente du jeu reste, et le mod devient un choix de plus sous Paramètres › Déplacement › Debout. AltUI doit être installé – le convertisseur construit le nouveau pak en partie à partir d'AltUI.pak.

```
python idlepak.pyz SomeIdleReplacer.pak --name SomeIdle --title "Some idle"
```

Copiez le IdleAltUI_SomeIdle.pak obtenu dans TheKillingAntidote\Mods\ et retirez le remplacement d'origine.

idlepak.pyz: https://github.com/Zyiakk/AltUI/releases/latest/download/idlepak.pyz · Détails: [README](https://github.com/Zyiakk/AltUI#idle-mods)

## Mods de marche et de course

Les mods de marche remplacent l'animation de Jodi quand elle marche ou court, donc un seul peut être actif. **walkpak.pyz** (dans la version publiée ; Python 3.8+, aucun paquet) transforme un tel remplacement en pak de mod à part : la marche du jeu reste, et le mod devient une puce dans Paramètres › Déplacement › Style de marche (et Style de course, s'il apporte une course). Comme pour idlepak, AltUI doit être installé.

```
python walkpak.pyz SomeWalkReplacer.pak --name Strut --title "Strut"
```

Copiez le WalkAltUI_Strut.pak obtenu dans TheKillingAntidote\Mods\.

walkpak.pyz: https://github.com/Zyiakk/AltUI/releases/latest/download/walkpak.pyz · Détails: [README](https://github.com/Zyiakk/AltUI#walk--run-mods)

## Mises à jour du mod et le second fichier

Ce qui démarre le panneau est volontairement séparé du panneau lui-même : tout ce que fait le mod vit dans le pak du Workshop. Quand cet élément se met à jour via Steam, le fichier que vous avez mis dans *~mods* **continue normalement de fonctionner – inutile d'y toucher**.

Le Blueprint Loader lui-même n'a besoin de rien : c'est un mod à part, mis à jour sur sa propre page. Un AltUI_Hook_P.pak antérieur à 1.5.0 ne doit pas rester dans ~mods (voir la remarque sous Installation) : supprimez-le ou remplacez-le par l'actuel.

**Utiliser le hook sans le Blueprint Loader :** depuis 1.8.0, AltUI applique aussi votre look à Jodi dans le menu principal et sur l'écran de chargement. Avec le hook seul, il faut pour cela l'AltUI_Hook_P.pak actuel – remplacez l'ancien pour l'obtenir ; dans les niveaux, l'ancien continue de fonctionner. Avec le Blueprint Loader, AltUI.pak s'en charge lui-même.

Aucune ressource du jeu n'est incluse ; tout ce qui se trouve dans le pak est généré.

## Ce que fait chaque combinaison

* **AltUI.pak seul** – rien ne démarre le panneau – B ne fait rien.
* **AltUI.pak + Blueprint Loader** – le loader lit la table d'AltUI et démarre le panneau. AltUI lui-même ne remplace rien du jeu ; le loader remplace la classe du gestionnaire de caméra du jeu, c'est ainsi qu'il fonctionne.
* **AltUI.pak + AltUI_Hook_P.pak** – le hook remplace le gestionnaire de caméra du jeu et démarre le panneau.
* **AltUI.pak + les deux** – aucun problème, rien n'est perdu. Les deux remplacent la même classe du jeu, donc un seul des deux paks l'emporte – et quel qu'il soit, AltUI démarre : par la table du loader, ou par le hook, qui démarre alors aussi les mods conçus pour le loader – en arrière-plan, si bien qu'ils apparaissent un instant après le chargement.
* **Le hook ou le loader sans AltUI.pak** – rien – il manque le mod lui-même.

## Ce qu'il ne peut pas faire

Deux limites bonnes à savoir :

* **Le maquillage prend une teinte, pas une nouvelle couleur.** La couleur est multipliée sur le dessin déjà présent : un dessin pâle ou neutre la prend presque entièrement, un dessin sombre ne peut qu'être assombri ou décalé. Le blanc signifie « inchangé », pas un maquillage blanc.
* **Un corps converti peut laisser voir des parties de lui-même à travers des vêtements moulants.** Le jeu les aplatit avec des morph targets qui se trouvent sur le maillage du corps, et un corps dont le maillage n'en apporte pas n'a rien pour aplatir. Cela tient au corps, pas à la conversion : le convertisseur garde ce que l'original possède, et là où l'original n'en a pas, rien ne peut en ajouter.

## Source & problèmes

https://github.com/Zyiakk/AltUI – code source (MIT), tous les téléchargements, rapports de bugs.
