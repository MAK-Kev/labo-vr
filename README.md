# Atelier VR

## Lancer
1. Double-clique sur **Demarrer.bat**. Une fenêtre noire s'ouvre, puis la page dans ton navigateur. Elle s'ouvre dans **Chrome** ou **Edge** : Opera GX et Firefox ne gèrent pas le casque.
2. **Casque relié au PC** : active Link dans le casque, puis clique **une fois** sur « Entrer dans le casque » sur la page. La première fois, dans Meta Horizon Link sur le PC, active **Paramètres → Général → Sources inconnues** : sans ça, le casque affiche « Source inconnue ».
3. **Casque sans fil** : ouvre dans le navigateur du casque l'adresse `https://192.168…:8443` affichée dans la fenêtre noire, puis tape le code. L'avertissement de sécurité est normal la première fois. Si Windows demande l'accès au réseau, accepte pour les réseaux **privés** seulement.

**Sans PC ni Link :** ouvre https://mak-kev.github.io/labo-vr/ dans le navigateur du casque. Décors, Zeus et modèles marchent, avec les mains ou les manettes. La première ouverture télécharge environ 40 Mo. Les vraies réponses de JARVIS et les fenêtres du PC demandent le PC allumé (point 3).

## Netteté
Dans le casque : panneau de gauche, onglet **Image**. « Automatique » part net et s'allège si le casque n'arrive plus à suivre, « Maximale » ne baisse jamais, « Fluide » économise la batterie. Si un panneau devient noir ou décalé, mets « Textes ultra nets » sur non.

## Ma vraie pièce (casque seul)
Sur la page, touche « Entrer dans ma vraie pièce ». Onglet **Ambiance** : « Poser sur un meuble », vise ton bureau, puis pince ou appuie sur la gâchette. Zeus garde sa place à la visite suivante ; « Oublier la place » l'efface. « Vrais objets devant » cache Zeus derrière tes mains et tes objets ; il s'active à l'entrée suivante.

## Avoir tout Claude dans l'atelier
Sur la page, clique sur « Ajouter une fenêtre ici » et choisis la fenêtre où claude.ai est ouvert. Elle devient un grand écran dans l'atelier. Tu écris avec ton vrai clavier et tu retrouves toutes tes discussions. En sans-fil, utilise « Envoyer une fenêtre au casque ».

## JARVIS
Il utilise **Claude Code** sur ton PC, avec ton abonnement. S'il est introuvable, installe-le depuis https://code.claude.com/docs, puis tape `claude` une fois dans un terminal pour te connecter.
Il lit le dossier `jarvis` et peut chercher sur le web. Il ne modifie aucun fichier.
**Ses yeux (casque sans fil, point 3) :** touche « Allumer la caméra » sur la page avant d'entrer, puis « Regarde » dans son panneau. La photo passe par ton PC jusqu'à Claude, puis elle est effacée du PC. Pour lui donner accès à un projet, ajoute son chemin dans `reglages/config.json` : `"dossiers": ["C:\\Users\\toi\\Documents\\zeus"]`.

## Tes modèles 3D
Dépose-les dans le dossier `modeles` : .glb, .gltf, .obj, .fbx ou .stl. Ils apparaissent dans l'atelier en 15 secondes.

**Depuis Roblox Studio :** Fichier → Beta Features → coche « glTF Export », puis redémarre Studio. Clic droit sur un modèle dans l'Explorateur → Save / Export → Export as glTF. Enregistre dans un sous-dossier de `modeles`, avec tous les fichiers ensemble. Les matériaux intégrés de Roblox (brique, bois…) peuvent manquer ; les MeshParts avec leurs textures passent bien.

**Depuis Blender :** Fichier → Exporter → glTF 2.0 (.glb). Un objet Blender = une pièce démontable.

## Arrêter
Ferme la fenêtre noire. Rien ne reste actif sur ton PC.
