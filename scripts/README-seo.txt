MENAGEUP — PUBLICATION DE PAGES DE PRESTATION

PAGES LOCALES AUTOUR DE TOURNAN — LOT DU 2 DECEMBRE 2026
Les 135 contenus sont dans content/local-town-pages.json. Le périmètre a été
élargi à toutes les communes à la demande d'Enzo, sans seuil de population.
Leur sélection géographique officielle (centres des communes, rayon de 20 km
à vol d'oiseau, départements 77/91/93/94 vérifiés) est documentée dans
content/ciblage-tournan-20km.json. Ce n'est pas une distance routière ni une
limite commerciale absolue. Tournan conserve sa page complète existante.
Les villes de plus de 10 000 habitants apparaissent d'abord dans le répertoire,
puis les autres par proximité. Toutes les pages restent accessibles sans JS.
La recherche porte sur les noms et tous les codes postaux ; l'affichage par
lots de 18 évite une liste interminable sur téléphone. Aucun avis n'est modifié.
select_towns.py permet de refaire le recensement officiel ; relire les contenus
avant de reconstruire si la liste des communes a changé.
Chaque texte conserve son repère local sourcé, sa question pratique et ses
consignes de préparation. Aucun cas client n'est déplacé dans une autre ville.
Les visuels de prestations portent une légende d'illustration ; les preuves
photographiques renvoient à leur réalisation à Châtres ou Pontault-Combault.

Ordre pour ce lot :
  python scripts/build_local_pages.py
  python scripts/build_town_pages.py
  python scripts/build_partners.py
  python scripts/harmonize_site.py
  python scripts/audit_site.py --output CHEMIN_EXTERIEUR_AU_SITE/audit.json
Les boutons de devis conservent la ville et la page d'origine. Le répertoire
/nettoyage-autour-tournan/ fonctionne aussi sans JavaScript ; la recherche et
les filtres de département s'ajoutent lorsque JavaScript est disponible.
Zaco Déco et Airbnb : logos fournis et relation confirmée par Enzo le 2 décembre.
Les dates des avis sont explicitement reportées par Enzo ; elles sont inchangées.
Rapports et captures du test local : C:/Users/ez/menageup-seo/2026-12-02/.
Cet aperçu n'est pas une publication ; l'accord final du lot reste nécessaire.

EN-TETE ET BAS DE PAGE COMMUNS
Apres chaque script de build qui regenere des pages, executer :
  python scripts/harmonize_site.py
Il donne a toutes les pages (hors accueil) le meme en-tete que l'accueil (Devis gratuit,
logo, Appeler, menu) et le meme bas de page (reseaux, siege social, mentions), et fait
s'ouvrir chaque page en haut. Styles : assets/site-chrome.css.

Les contenus relus sont dans content/services.json. Le script produit du HTML
statique, les métadonnées, le fil d'Ariane et les images du sitemap. Il ne déploie pas.
Une même famille de recherches partage une page tant que son besoin reste identique.

1. Vérifier l'offre, les accès et la capacité d'intervention avant d'ajouter une prestation.
2. Ajouter un contenu original dans services.json et ses images dans assets/images.
   Image principale WebP 1536×1024 ; variantes -640.webp et -960.webp.
   Le logo officiel reste /logo-v3.png. Distinguer illustrations et vrais cas clients.
3. Exécuter : python scripts/build_services.py
   lastmod change seulement si le HTML généré change. Les anciens contenus ne sont
   pas datés artificiellement à chaque exécution. Revoir le maillage depuis une page pertinente.
4. Installer si nécessaire : python -m pip install -r scripts/requirements-seo.txt
5. Vérifier : python scripts/audit_site.py --root . --output C:/chemin/exterieur/audit.json
   Node.js doit être disponible pour la validation du JavaScript.
6. Tester le rendu sur téléphone et ordinateur, le prédevis et les cas d'échec du
   formulaire avec transports interceptés. Ne pas créer de demandes clients de test en production.
7. Montrer l'aperçu et obtenir l'accord avant publication, conformément à AGENTS.md.
8. Après publication, contrôler dans Search Console l'indexation et la canonical choisie.
   Comparer sur des périodes et filtres identiques. Compter séparément demandes,
   devis, contrats et marge. Une miniature Google ou une première position ne sont pas garanties.

Les données brutes et candidats de recherche du 77 sont dans le dossier privé
C:/Users/ez/menageup-seo/audit-2026-10-13. Ne pas publier ces rapports internes dans le site.

REALISATIONS REELLES
Les dossiers sont dans content/realisations.json. Ajouter seulement les faits
confirmés : prestation, commune, ordre des photographies et résultat visible.
Conserver les originaux privés. Ne pas transformer une illustration en preuve
client, ni inventer prix, délai, surface ou avis. Le logo réel est /logo-v3.png.
Les images WebP et leurs variantes sont dans assets/realisations/. Supprimer les
métadonnées des dérivés publics ; ne pas agrandir les photographies peu définies.
Exécuter : python scripts/build_realisations.py
Le script maintient les trois pages actuelles (hub et dossiers), leurs images
dans le sitemap et leur lastmod uniquement si le HTML change. Il conserve les
entrées des autres pages. L'audit et les contrôles visuels ci-dessus s'appliquent
également aux dossiers, avec les liens vers les services et le formulaire.

MENTIONS COMMERCIALES
Vérifier déclaration SAP et activation de l'avance immédiate avant d'en promettre
le bénéfice chez MénageUp. Sans preuve, expliquer les conditions d'éligibilité.
Les prestations de débarras, chantier et nettoyage professionnel ne reçoivent
pas la promesse fiscale du ménage au domicile d'un particulier.

CONSEILS ET MAILLAGE
Les guides de /conseils/ expliquent comment préparer une intervention. Chaque
guide garde un besoin distinct de la page de prestation vers laquelle il renvoie.
Les réalisations restent des preuves séparées : ne pas fusionner les faits ou
les photographies de deux interventions pour illustrer une prestation combinée.
Exécuter les générateurs en série, jamais simultanément :
  python scripts/build_services.py
  python scripts/build_realisations.py
  python scripts/build_guides.py
Puis lancer l'audit du site et les contrôles visuels sur l'ensemble produit.
Les trois générateurs partagent le sitemap : vérifier les liens et leurs cibles
après la dernière génération, y compris accueil, guides et réalisations.

LOT LOCAL DU 22 OCTOBRE 2026
Après les trois générateurs ci-dessus, exécuter en série :
  python scripts/build_local_pages.py
  python scripts/build_partners.py
  python scripts/build_reviews.py
  python scripts/enrich_seo_navigation.py
Le premier construit la page relue de Tournan et le répertoire des communes du 77.
Le second ajoute leurs accès depuis les pages du sitemap et conserve leurs dates
si aucun HTML ne change. Le répertoire utilise content/communes-77.json, extrait
de l’API administrative officielle le 22 octobre 2026. Il ne crée pas de pages de
ville automatiques et ne certifie pas la disponibilité commerciale d’un créneau.
Les nouveaux guides relus sont dans content/guides-logistique.json.
L’identité d’entreprise et son siège confirmé sont dans company-location.json.
seo_shared.py produit une Organization avec son siège visible : ce modèle ne
déclare pas d’agence locale ni d’adresse d’accueil du public à Tournan. L’adresse
de la fiche Google reste distincte ; aucune modification du compte n’est faite.
L’audit contrôle aussi la concordance entre ce siège balisé et le texte visible.

MESURE RÉELLE ET CONFIDENTIALITÉ
  python scripts/measure_gsc.py --input C:/dossier-prive/gsc --output C:/dossier-prive/bilan.json
Fournir les CSV officiels, avec Graphique.csv et Filtres.csv. Le script refuse un
rapport privé dans le site public et une comparaison à 28 jours sans 56 journées
consécutives sous le même filtre. Les sommes du tableau Pages sont distinguées
des totaux de propriété ; les requêtes nommées ne couvrent pas tous les clics.
Ce script n’accède à aucun compte Google et ne prouve pas une indexation actuelle.
Le contrôle d’une page dans Search Console reste une opération distincte.
Les partenaires confirmés se gèrent dans content/partners.json : nom, secteur,
logo fourni et fond d’affichage. Ne pas ajouter de témoignage, d’agence ou de
lien externe sans information confirmée. build_partners.py actualise le carrousel
de l’accueil, /ils-nous-font-confiance/ et leur entrée au sitemap. Il conserve les
dates quand le contenu ne change pas. Contrôler le toucher, le clavier, la pause,
le mode sans JavaScript et la préférence de réduction des mouvements.
Par défaut, un nouveau logo est affiché en entier avec object-fit:contain.
display_fit=background-crop est réservé aux marges des trois carrés actuels,
dont le cadrage a été contrôlé. Ne pas l’ajouter à un nouveau logo sans revue.
Pour dater un lot de contenu relu, définir MENAGEUP_CONTENT_DATE au format ISO
avant la génération, par exemple dans PowerShell :
  $env:MENAGEUP_CONTENT_DATE = '2026-10-14'
Les builders services et réalisations valident cette date ; à défaut, ils utilisent
la date du système. Ils ne changent le lastmod que d'une page ajoutée ou dont le
HTML a changé. Le dernier générateur conserve les dates des autres familles.
L'accueil et l'ancienne page /nettoyage-fin-de-chantier-77/ sont édités à la main :
leur lastmod doit être actualisé séparément quand leur contenu est modifié.
Vérifier aussi les liens Conseils dans les menus desktop et mobile, les liens
contextuels en bas des services et dossiers, et l'accès aux avis Google.

GUIDES : CONTENU ET DATE
Éditer content/guides-logement.json ou content/guides-chantier.json ; tableaux,
sommaires, métadonnées et liens de devis sont produits par build_guides.py.
updated_at indique la date réelle de la dernière revue au format AAAA-MM-JJ.
published_at est facultatif : le renseigner seulement à la publication réelle,
puis reconstruire les guides. Tant qu'il est absent, aucune datePublished n'est
inventée. Les légendes distinguent toujours illustration et réalisation réelle.
quote_fields permet une trame de demande différente d'une checklist de contrôle.
Sans JavaScript, textes, sommaires, tableaux et trames restent accessibles.
Après publication, relever indexation, requêtes/pages et demandes qualifiées
avec leur page source. Le compteur de pages ou le score local de l'audit ne
mesurent ni les positions Google ni les ventes ; comparer à période égale.

AVIS GOOGLE — CONTENU FOURNI LE 26 OCTOBRE 2026
content/google-reviews.json contient les sept avis transmis par Enzo, retranscrits
sans montants ni dates relatives. Yaya est un extrait visible dans la capture.
build_reviews.py remplace uniquement #avis, ajoute ses deux assets et actualise
le lastmod de l’accueil si le contenu change. Il ne consulte pas de compte Google,
ne prétend pas être un flux en direct et n’ajoute pas d’AggregateRating.
Les clones de boucle sont créés par le navigateur, masqués à l’accessibilité
et inertes. Les sept avis d’origine restent lisibles sans JavaScript.
Contrôler la jonction de boucle, la pause, le clavier, le toucher et le lien source.
