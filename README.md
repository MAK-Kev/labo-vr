# Atelier VR

## Lancer
1. Double-clique sur **Demarrer.bat**. Une fenêtre noire s'ouvre, puis la page dans ton navigateur. Elle s'ouvre dans **Chrome** ou **Edge** : Opera GX et Firefox ne gèrent pas le casque.
2. **Casque relié au PC** : active Link dans le casque, puis clique **une fois** sur « Entrer dans le casque » sur la page. La première fois, dans Meta Horizon Link sur le PC, active **Paramètres → Général → Sources inconnues** : sans ça, le casque affiche « Source inconnue ».
3. **Casque sans fil** : ouvre dans le navigateur du casque l'adresse `https://192.168…:8443` affichée dans la fenêtre noire, puis tape le code. L'avertissement de sécurité est normal la première fois. Si Windows demande l'accès au réseau, accepte pour les réseaux **privés** seulement.

**Sans PC ni Link :** ouvre https://mak-kev.github.io/labo-vr/ dans le navigateur du casque. Décors, Zeus et modèles marchent, avec les mains ou les manettes. La première ouverture télécharge environ 40 Mo. Les vraies réponses de JARVIS et les fenêtres du PC demandent le PC allumé (point 3).

## Graphismes
Dans le casque : panneau de gauche, onglet **Graphismes**. Les mêmes réglages sont sur la page, avant d'entrer. Tout est gardé pour la fois suivante.
- **Quatre niveaux** : Fluide, Équilibré, Beau (au départ), Ultra.
- **À ta façon** : résolution, bords allégés, images par seconde, contours lissés, reflets, vitre et pluie, relief, netteté de biais, textes ultra nets, filtre de netteté.
- **Alléger si ça saccade** : baisse seulement la résolution quand le casque ne suit plus, puis la remonte. Mets « Non » pour garder ton réglage quoi qu'il arrive.
- **Afficher le compteur** : montre les images par seconde et la part d'images en retard. Vise moins de 5 % en retard.
- Un panneau devient noir ou décalé ? Mets « Textes ultra nets » sur non.
- Un souci dans le casque ? En bas de la page, ouvre « Rapport de ta dernière visite » et envoie une photo à Claude.

## Toucher, attraper, tourner
- **De près** (mains ou manettes) : le rayon disparaît. Touche un bouton du bout du doigt. Ferme la main (ou serre la poignée) sur un panneau ou une fenêtre du PC pour le déplacer : il se tourne vers toi. À deux mains, écarte pour l'agrandir. Ta place est gardée pour la fois suivante, « Recentrer » remet tout comme au départ.
- **De loin** : vise avec le rayon, puis pince ou appuie sur la gâchette. La poignée de la manette déplace le panneau visé.
- **Zeus** : pince une pièce pour la sortir, ferme la main sur lui pour le prendre en entier.
- **Plateau** : fais-le tourner par son bord, du bout du doigt, en pinçant, ou avec le rayon. Il garde son élan. Bouton « Tourner » pour qu'il tourne tout seul.

## Zeus
Onglet **Modèle**, ou sur la page avant d'entrer :
- **Trois looks** sur le même squelette (Mochi, Braise, Nova), cinq couleurs par look.
- **Six poses** : À l'affût, Jouer, Debout, Assis, Couché, Dressé.
- **Habillé, transparent ou squelette.** Le squelette ne change jamais, seul l'extérieur change.

Il te suit des yeux. Touche son nez, soulève-le, repose-le ailleurs ou lâche-le de haut : il réagit. Si tu ne fais rien pendant un moment, il s'endort ; touche-le pour le réveiller. Tu peux aussi parler à JARVIS : « Zeus, assis », « couche-toi », « mets Braise », « tourne ».

Les poses n'utilisent que les 8 moteurs de pattes prévus. Les pieds restent à plat grâce à une cheville souple, à prévoir sur le vrai robot. Les yeux des looks sont dessinés sur la coque ; les yeux motorisés restent dans le squelette.

## Link met trop longtemps à ouvrir la VR
Avec Link, Chrome et Edge peuvent mettre 1 à 2 minutes. Le logo qui tourne dans le casque est normal : garde le casque et ne ferme rien. Pour éviter l'attente :
- **Sans Link** : point 3 ci-dessus. Tu gardes JARVIS et les fenêtres du PC.
- **Avec Link** : ferme l'atelier et lance **Demarrer VR rapide.bat**. Il ouvre une fenêtre à part sans la protection « bac à sable » du navigateur, qui est sans doute ce que Link attend. Il t'explique le risque et te demande ton accord à chaque fois. Cette fenêtre ne peut ouvrir que l'atelier.

## Ma vraie pièce (casque seul)
Sur la page, touche « Entrer dans ma vraie pièce ». Onglet **Ambiance** : « Poser sur un meuble », vise ton bureau, puis pince ou appuie sur la gâchette. Tu peux aussi y passer depuis l'atelier : le casque ferme le décor, puis demande parfois un appui sur « Continuer dans ma vraie pièce ». Zeus garde sa place à la visite suivante ; « Oublier la place » l'efface. « Vrais objets devant » cache Zeus derrière tes mains et tes objets ; il s'active à l'entrée suivante.

## Avoir tout Claude dans l'atelier
Sur la page, clique sur « Ajouter une fenêtre ici » et choisis la fenêtre où claude.ai est ouvert. Elle devient un grand écran dans l'atelier. Tu écris avec ton vrai clavier et tu retrouves toutes tes discussions. En sans-fil, utilise « Envoyer une fenêtre au casque ».

## JARVIS
**Sans PC** (lien GitHub) : il pilote l'atelier. Zeus (démonter, poses, looks), décors, minuteur, musique. Touche « Que sais-tu faire ? » dans son panneau pour la liste. Dans le casque, dicte avec la touche micro du clavier.
**Avec le PC allumé** (point 3) : de vraies réponses. Il utilise **Claude Code** sur ton PC, avec ton abonnement. S'il est introuvable, installe-le depuis https://code.claude.com/docs, puis tape `claude` une fois dans un terminal pour te connecter.
Il lit le dossier `jarvis` et peut chercher sur le web. Il ne modifie aucun fichier.
**Ses yeux (casque sans fil, point 3) :** touche « Allumer la caméra » sur la page avant d'entrer, puis « Regarde » dans son panneau. La photo passe par ton PC jusqu'à Claude, puis elle est effacée du PC. Pour lui donner accès à un projet, ajoute son chemin dans `reglages/config.json` : `"dossiers": ["C:\\Users\\toi\\Documents\\zeus"]`.

## Tes modèles 3D
Dépose-les dans le dossier `modeles` : .glb, .gltf, .obj, .fbx ou .stl. Ils apparaissent dans l'atelier en 15 secondes.

**Depuis Roblox Studio :** Fichier → Beta Features → coche « glTF Export », puis redémarre Studio. Clic droit sur un modèle dans l'Explorateur → Save / Export → Export as glTF. Enregistre dans un sous-dossier de `modeles`, avec tous les fichiers ensemble. Les matériaux intégrés de Roblox (brique, bois…) peuvent manquer ; les MeshParts avec leurs textures passent bien.

**Depuis Blender :** Fichier → Exporter → glTF 2.0 (.glb). Un objet Blender = une pièce démontable.

## Arrêter
Ferme la fenêtre noire. Rien ne reste actif sur ton PC.
