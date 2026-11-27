# Guide pas à pas — premier test de l'extension Twitch avec ton Discord de test

Ce guide part de zéro. Il explique chaque compte à créer, chaque logiciel à installer et chaque valeur à
copier. Compte **environ 2 heures** la première fois ; les fois suivantes, le démarrage prend 2 minutes
(partie 9).

> Les libellés des sites (Discord, Twitch, ngrok) changent parfois un peu. Si un bouton n'a pas exactement
> le même nom, cherche le plus proche ; le principe reste le même.

---

## Partie 0 — Vue d'ensemble

### Ce qu'on va faire tourner

```
  Ton chat / ta chaîne Twitch                    Ton serveur Discord de test
  ┌──────────────────────────┐                   ┌────────────────────────────┐
  │ Panneau d'extension      │                   │ #statut-trn  : 🟢 🟡 🔴     │
  │ (hébergé par Twitch)     │                   │ #demandes-trn: fiches       │
  └────────────┬─────────────┘                   └──────────────┬─────────────┘
               │ HTTPS                                          │
               ▼                                                │
     https://xxxx.ngrok-free.app   ◄── tunnel ngrok ──┐         │
                                                      │         │
                               Ton ordinateur : service « acces_trn » (Python)
```

- Le **service** tourne sur ton ordinateur. Il contient le bot Discord et répond au panneau Twitch.
- Le **panneau** de l'extension est hébergé par Twitch. Il doit joindre ton ordinateur **en HTTPS** :
  c'est le rôle de **ngrok**, qui donne une adresse publique (ton « domaine ») menant à ton ordinateur.
- Tu n'as **rien à acheter** : ngrok gratuit fournit automatiquement un domaine en `.ngrok-free.app`
  (ou `.ngrok-free.dev`). Pas besoin d'acheter un nom de domaine.

### Les comptes nécessaires (tous gratuits)

| Compte | Pourquoi | Remarque |
|---|---|---|
| GitHub (le tien) | Télécharger le code | Tu as déjà accès au dépôt `dorev/coffeetime` |
| Discord (le tien) | Créer le serveur de test et le bot | La 2FA Discord peut être demandée pour voir le jeton du bot |
| **Twitch « streamer »** | Ta chaîne de test + la console développeur | **2FA obligatoire** pour la console développeur |
| **Twitch « viewer »** (2ᵉ compte) | Tester ce que voit un viewer, puis un mod | Une autre adresse courriel ; pas besoin de 2FA |
| ngrok | Tunnel HTTPS | Inscription gratuite |

### Les logiciels

| Logiciel | Pourquoi |
|---|---|
| Python 3.11 ou plus récent | Faire tourner le service |
| Un éditeur de texte (VS Code conseillé) | Modifier le fichier de configuration `.env` |
| ngrok | Le tunnel |
| Git (facultatif) | Télécharger le code ; on peut aussi prendre un .zip |
| Un navigateur (Chrome, Firefox, Edge) | Tous les réglages se font sur le Web |

### Carnet de valeurs

Tout au long du guide, tu vas copier des valeurs. Ouvre un fichier texte temporaire (bloc-notes) et note-les
au fur et à mesure ; à la partie 6 tu les reportes dans `.env`. **Ne partage jamais** ces valeurs : ce sont
des mots de passe.

| Valeur | Partie où on l'obtient |
|---|---|
| Domaine ngrok (`https://….ngrok-free.app`) | 3 |
| Jeton du bot Discord | 4 |
| ID du serveur, ID du rôle TRN, ID du salon `#demandes-trn` | 4 |
| Invitation Discord | 4 |
| Client ID, Client Secret, Extension Secret de l'extension | 5 |

---

## Partie 1 — Préparer ton ordinateur (20 min)

### 1.1 Installer Python

**Windows**
1. Aller sur <https://www.python.org/downloads/> → bouton **Download Python 3.x**.
2. Lancer l'installateur. **Important : cocher « Add python.exe to PATH »** en bas de la première fenêtre,
   puis **Install Now**.
3. Vérifier : ouvrir **PowerShell** (menu Démarrer → taper « PowerShell ») et taper :
   ```powershell
   python --version
   ```
   → doit afficher `Python 3.11` ou plus. Si Windows ouvre le Microsoft Store, l'option PATH n'a pas été
   cochée : relancer l'installateur → *Modify* ou réinstaller.

**macOS**
1. <https://www.python.org/downloads/> → télécharger et installer le paquet `.pkg`.
2. Vérifier dans **Terminal** (Applications → Utilitaires) :
   ```bash
   python3 --version
   ```
   Sur macOS, utilise `python3` partout où ce guide écrit `python`.

### 1.2 Installer un éditeur

<https://code.visualstudio.com/> → installer **Visual Studio Code**. Il permet d'ouvrir le dossier du projet
et de modifier `.env` (le Bloc-notes de Windows cache parfois les fichiers qui commencent par un point).

### 1.3 Récupérer le code

Le code est sur la branche **`claude/twitch-discord-moderation-bot-c1zyk7`** du dépôt `dorev/coffeetime`.

**Option A — sans Git (le plus simple)**
1. Connecté à GitHub, ouvrir :
   <https://github.com/dorev/coffeetime/archive/refs/heads/claude/twitch-discord-moderation-bot-c1zyk7.zip>
2. Décompresser le .zip, puis renommer le dossier obtenu en `acces-trn` et le placer, par exemple, dans
   `Documents`.

**Option B — avec Git**
```bash
git clone -b claude/twitch-discord-moderation-bot-c1zyk7 https://github.com/dorev/coffeetime.git acces-trn
```

### 1.4 Installer le projet

Ouvrir un terminal **dans le dossier du projet** :
- VS Code : *Fichier → Ouvrir le dossier…* → choisir `acces-trn`, puis *Terminal → Nouveau terminal*.

Puis taper, une ligne à la fois :

**Windows (PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
```
Si PowerShell refuse d'activer l'environnement (« l'exécution de scripts est désactivée ») :
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
répondre **O** (Oui), puis relancer `.venv\Scripts\Activate.ps1`.

**macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

✅ **Résultat attendu :** `pytest` se termine par une ligne verte du genre `77 passed`.
Le début de ta ligne de commande affiche maintenant `(.venv)` : l'environnement est activé.
Il faudra le réactiver (`Activate.ps1` ou `source …`) à chaque nouveau terminal.

---

## Partie 2 — Créer le fichier de configuration `.env` (5 min)

1. Dans VS Code, clic droit sur `.env.example` → **Copier**, puis clic droit dans la liste → **Coller**,
   et renommer la copie en **`.env`** (exactement, avec le point, sans `.example`).
   (Ou en ligne de commande : Windows `copy .env.example .env` · macOS `cp .env.example .env`.)
2. Générer une clé secrète :
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
   Copier le résultat.
3. Dans `.env`, remplir pour l'instant ces lignes :
   ```
   SECRET_KEY=<la clé générée>
   AUTH_MODE=password
   ADMIN_PASSWORD=<un mot de passe d'au moins 12 caractères, pour la page /admin>
   REQUEST_COOLDOWN_MINUTES=1
   ```
   `REQUEST_COOLDOWN_MINUTES=1` raccourcit le délai entre deux demandes à 1 minute pour les tests
   (10 minutes en vrai).
4. **Vider** les lignes qui concernent Discord OAuth et la commande chat, si elles ont une valeur :
   `DISCORD_CLIENT_ID=`, `DISCORD_CLIENT_SECRET=`, `BOT_SETUP_KEY=` doivent rester **vides**.

Le reste sera rempli à la partie 6.

---

## Partie 3 — ngrok : ton adresse HTTPS publique (15 min)

### 3.1 Créer le compte
1. <https://ngrok.com> → **Sign up** (courriel, Google ou GitHub).
2. Une fois connecté, tu arrives sur le tableau de bord (*dashboard.ngrok.com*).

### 3.2 Installer ngrok
- Le tableau de bord affiche une page **Setup & Installation** avec les instructions pour ton système.
- **Windows** : télécharger le .zip, le décompresser (par exemple dans `C:\ngrok`), ou, si tu as winget :
  `winget install ngrok -s msstore`.
- **macOS** : `brew install ngrok` (si tu as Homebrew), sinon télécharger le .zip et placer `ngrok` dans
  `/usr/local/bin`.

### 3.3 Connecter ngrok à ton compte
Dans le tableau de bord : **Your Authtoken** → copier la commande affichée, qui ressemble à :
```bash
ngrok config add-authtoken 2abc...xyz
```
et la lancer dans un terminal. (Sur Windows, si `ngrok` n'est pas reconnu, lancer la commande depuis le
dossier où se trouve `ngrok.exe` : `C:\ngrok\ngrok.exe config add-authtoken …`.)

### 3.4 Trouver ton domaine gratuit
Tableau de bord → **Domains** (ou *Universal Gateway → Domains*). Ton compte gratuit a **un domaine fixe**
attribué automatiquement, par exemple `exemple-lapin-42.ngrok-free.app`. Il ne change pas.
👉 Note-le dans ton carnet sous la forme **`https://exemple-lapin-42.ngrok-free.app`**.

### 3.5 Lancer le tunnel
Ouvrir **un terminal séparé** (il restera ouvert pendant tout le test) :
```bash
ngrok http 8000
```
Avec un compte gratuit, ngrok utilise automatiquement ton domaine. Si la ligne **Forwarding** affiche une
autre adresse, préciser ton domaine :
```bash
ngrok http --url=exemple-lapin-42.ngrok-free.app 8000
```
(avec une ancienne version de ngrok : `--domain=` au lieu de `--url=`).

✅ **Résultat attendu :** une ligne
`Forwarding  https://exemple-lapin-42.ngrok-free.app -> http://localhost:8000`.
Si tu ouvres cette adresse maintenant, ngrok affiche une erreur (« … failed to establish a connection … ») :
c'est normal, le service n'est pas encore démarré.

---

## Partie 4 — Discord : serveur de test et bot (30 min)

### 4.1 Créer le serveur de test
1. Dans Discord, colonne de gauche → **+** (Ajouter un serveur) → **Créer le mien** → **Pour moi et mes amis**
   → nom : « TRN test » → **Créer**.

### 4.2 Activer le Mode développeur
Paramètres utilisateur (roue dentée en bas à gauche) → **Avancés** → activer **Mode développeur**.
Cela ajoute « Copier l'identifiant » aux clics droits.

### 4.3 Créer le rôle TRN et te l'attribuer
1. Clic sur le nom du serveur → **Paramètres du serveur** → **Rôles** → **Créer un rôle** → nom : `TRN` →
   **Enregistrer les modifications**.
2. Toujours dans **Rôles** → `TRN` → onglet **Gérer les membres** → **Ajouter des membres** → te choisir.

### 4.4 Créer les deux salons privés
Pour chacun de `statut-trn` et `demandes-trn` :
1. **+** à côté de « Salons textuels » → nom → activer **Salon privé** → **Suivant**.
2. Ajouter le rôle **TRN** → **Créer le salon**.

### 4.5 Créer une invitation permanente
Clic droit sur le serveur → **Inviter des gens** → **Modifier le lien d'invitation** → *Expire après* :
**Jamais** → **Générer un nouveau lien** → copier (`https://discord.gg/…`).
👉 Carnet : **invitation Discord**. (C'est là qu'arrivent les viewers qui cliquent « Parler à un·e TRN ».)

### 4.6 Créer l'application et le bot
1. Aller sur <https://discord.com/developers/applications> (connecté avec ton compte Discord).
2. **New Application** → nom : « Accès TRN test » → accepter les conditions → **Create**.
3. Menu de gauche → **Bot** :
   - **Reset Token** → confirmer (Discord peut demander ton mot de passe ou ton code 2FA) →
     **Copy**. 👉 Carnet : **jeton du bot**. Il ne s'affiche qu'une fois ; si tu le perds, refais *Reset Token*.
   - Laisser les trois *Privileged Gateway Intents* **désactivés** (inutiles).
4. Menu de gauche → **OAuth2** → section **OAuth2 URL Generator** :
   - *Scopes* : cocher **bot** et **applications.commands**.
   - *Bot Permissions* (apparaît en dessous) : cocher **View Channels**, **Send Messages**, **Embed Links**,
     **Read Message History**, **Mention Everyone**.
   - *Integration type* : **Guild Install**.
   - Copier l'URL générée en bas de page, l'ouvrir dans le navigateur → choisir le serveur **TRN test** →
     **Continuer** → **Autoriser**.
   ✅ Le bot apparaît dans la liste des membres (hors ligne pour l'instant).

### 4.7 Donner au bot l'accès aux salons privés
Pour chacun des deux salons `statut-trn` et `demandes-trn` :
roue dentée du salon (**Modifier le salon**) → **Permissions** → **Ajouter des membres ou des rôles** →
choisir le bot « Accès TRN test » → **Terminé**.

### 4.8 Copier les identifiants
- Clic droit sur l'icône du serveur → **Copier l'identifiant du serveur** → 👉 Carnet : **ID serveur**.
- Paramètres du serveur → **Rôles** → clic droit (ou « ⋯ ») sur `TRN` → **Copier l'identifiant du rôle** →
  👉 Carnet : **ID rôle TRN**.
- Clic droit sur le salon `#demandes-trn` → **Copier l'identifiant du salon** → 👉 Carnet : **ID salon demandes**.

Ce sont de longs nombres (environ 18 chiffres).

---

## Partie 5 — Twitch : comptes de test et extension (35 min)

### 5.1 Les deux comptes Twitch
1. **Compte « streamer »** : ton compte de test (ou en créer un sur <https://www.twitch.tv/signup>).
2. **Compte « viewer »** : un 2ᵉ compte, avec une autre adresse courriel. Astuce : utiliser une
   **fenêtre de navigation privée** (ou un autre navigateur) pour ce compte, pour être connecté aux deux
   en même temps.

### 5.2 Activer la 2FA sur le compte streamer (obligatoire)
Connecté avec le compte streamer : avatar en haut à droite → **Paramètres** → **Sécurité et confidentialité**
→ section **Sécurité** → **Configurer l'authentification à deux facteurs**. Twitch demande un numéro de
téléphone (SMS) ; tu peux ensuite utiliser une application d'authentification.

### 5.3 Créer l'extension
1. Aller sur <https://dev.twitch.tv/console> (connecté avec le compte streamer) → accepter les conditions
   si demandé. Si la console demande la 2FA alors que tu viens de l'activer, **recharger la page**.
2. Onglet **Extensions** → **Create Extension**.
3. *Name* : « Acces TRN test » + quelque chose d'unique (ex. tes initiales). Le nom doit être unique sur
   tout Twitch. → **Continue**.
4. *Type of Extension* : cocher **Panel** uniquement. Les autres champs (description, etc.) peuvent rester
   vides ou sommaires pour un test. → **Create Extension Version**.

Tu arrives sur la page de la **version 0.0.1**, avec plusieurs onglets.

### 5.4 Régler la version
1. Onglet **Asset Hosting** :
   - *Panel Viewer Path* : `panel.html`
   - *Panel Height* : `500`
   - **Save Changes**.
2. Onglet **Capabilities** :
   - *Allowlist for URL Fetching Domains* : ton domaine ngrok complet, ex.
     `https://exemple-lapin-42.ngrok-free.app`
   - *Request Identity Link* : **Yes / activé** (permet aux mods de partager leur pseudo)
   - **Save Changes**.
3. Onglet **Access** :
   - *Testing Account Allowlist* : ajouter le nom de ton compte streamer **et** de ton compte viewer
     (un nom par ligne ou séparés par des virgules).
   - **Save Changes**.

### 5.5 Copier les secrets de l'extension
En haut à droite de la page de l'extension : **Extension Settings** (ou *Manage* → *Extension Settings*).
- **Client ID** : 👉 Carnet.
- **Twitch API Client Secret** (ou *Client Secret*) : bouton **New Secret / Generate** → 👉 Carnet.
- **Extension Secret** (ou *Extension Secrets* → *Show / Create New Secret*) : une longue chaîne qui se
  termine souvent par `=` → 👉 Carnet.

> L'extension sert aussi d'« application Twitch » : pas besoin d'en créer une autre.

---

## Partie 6 — Démarrer le service (15 min)

### 6.1 Compléter `.env`
Ouvrir `.env` dans VS Code et remplir avec ton carnet :
```
BASE_URL=https://exemple-lapin-42.ngrok-free.app
DESTINATION_URL=https://discord.gg/<ton invitation>

DISCORD_BOT_TOKEN=<jeton du bot>
DISCORD_GUILD_ID=<ID serveur>
DISCORD_ROLE_ID=<ID rôle TRN>
DISCORD_REQUESTS_CHANNEL_ID=<ID salon demandes>

TWITCH_CLIENT_ID=<Client ID de l'extension>
TWITCH_CLIENT_SECRET=<Client Secret de l'extension>
EXTENSION_CLIENT_ID=<le même Client ID>
EXTENSION_SECRET=<Extension Secret>
```
Points d'attention :
- **pas d'espace** autour du `=`, pas de guillemets ;
- `BASE_URL` **sans** `/` à la fin ;
- enregistrer le fichier (Ctrl+S / Cmd+S).

### 6.2 Lancer le service
Le terminal ngrok de la partie 3.5 doit toujours tourner. Dans le terminal de VS Code (environnement
`(.venv)` activé) :
```bash
python -m acces_trn
```
✅ **Résultat attendu**, après quelques secondes :
```
Uvicorn running on http://127.0.0.1:8000
Bot Discord connecté en tant que Accès TRN test#1234
```
- Dans Discord, le bot passe **en ligne** (pastille verte).
- Ouvrir `https://exemple-lapin-42.ngrok-free.app` dans le navigateur : ngrok peut afficher une page
  d'avertissement → **Visit Site**. Tu dois voir la page « L'équipe n'est pas en ligne présentement ».

Si le terminal affiche **« Erreur de configuration : … »**, le message indique la ligne de `.env` à corriger.

### 6.3 Préparer et téléverser le panneau
1. Ouvrir **un nouveau terminal** dans VS Code (+), réactiver l'environnement
   (`.venv\Scripts\Activate.ps1` ou `source .venv/bin/activate`), puis :
   ```bash
   python -m acces_trn.package_extension
   ```
   ✅ `dist/extension.zip créé pour https://exemple-lapin-42.ngrok-free.app`
2. Console Twitch → ton extension → version 0.0.1 → onglet **Files** → *Upload Version Assets* →
   **Choose File** → `dist/extension.zip` (dans le dossier du projet) → **Upload**.
3. Onglet **Status** (ou *Version Status*) → **Move to Hosted Test** → confirmer.
   *(Si le bouton reste grisé, la console indique ce qui manque, en général un champ de l'onglet Asset Hosting.)*

---

## Partie 7 — Tout brancher (10 min)

### 7.1 Discord
1. Dans `#statut-trn`, taper `/panneau-statut` puis **Entrée**.
   *(La commande apparaît dans le menu dès que tu tapes `/`. Si elle n'apparaît pas : attendre une minute
   et recharger Discord avec Ctrl+R / Cmd+R.)*
   ✅ Le bot publie le panneau rouge avec trois boutons. Survoler le message → « ⋯ » → **Épingler le message**.
2. Taper `/chaine ajouter` → dans le champ *nom*, le **nom de ta chaîne streamer** (tel qu'il apparaît dans
   l'adresse `twitch.tv/<nom>`) → **Entrée**.
   ✅ « ✅ **TaChaine** est inscrite. »

### 7.2 Twitch : installer le panneau sur ta chaîne
Avec le compte **streamer** :
1. Console → ton extension → page de la version → bouton **View on Twitch and Install**.
2. **Installer**.
3. Puis **Mes extensions** (ou *Configurer*) → sous « Acces TRN test » : **Activer** →
   **Activer en tant que Panneau 1**.
4. Ouvrir ta chaîne (`https://www.twitch.tv/<ta chaîne>`) → descendre sous la vidéo (section **À propos**) :
   le panneau « TRN hors ligne » est là. Pas besoin d'être en direct.

---

## Partie 8 — Scénarios de validation (30 min)

Coche au fur et à mesure. « Viewer » = ton 2ᵉ compte, en fenêtre privée.

| ✓ | # | Qui | Action | Résultat attendu |
|---|---|---|---|---|
| ☐ | 1 | TRN | Discord, panneau épinglé : **🔴 TRN hors ligne** | Panneau Discord rouge ; `BASE_URL` affiche « TRN hors ligne » |
| ☐ | 2 | Streamer | Ouvrir ta chaîne | Panneau Twitch : « TRN hors ligne » + zone « Réservé au streamer et aux mods » |
| ☐ | 3 | TRN | Discord : **🟢 TRN disponible** | Le panneau Twitch passe au vert en moins d'une minute (ou en rechargeant) |
| ☐ | 4 | Streamer | Panneau : message « test 1 » → **Demander un·e TRN** | Panneau : « ✅ Demande transmise » ; fiche dans `#demandes-trn` **avec mention @TRN**, « Via : extension Twitch · <ta chaîne> » ; **rien dans le chat** |
| ☐ | 5 | TRN | Discord : **Je m'en occupe** sur la fiche | Fiche verte avec ton nom ; un 2ᵉ clic répond « déjà prise en charge » |
| ☐ | 6 | Streamer | Redemander tout de suite | « ⏳ … Attends 1 minute » ; **aucune** nouvelle fiche |
| ☐ | 7 | TRN + streamer | **🔴**, attendre 1 min, redemander | « ⚠️ Aucun·e TRN n'est disponible » + ressources ; fiche « (aucun TRN en service) » **sans mention** |
| ☐ | 8 | Viewer | Ouvrir ta chaîne | Statut visible, **pas** de zone de demande |
| ☐ | 9 | Streamer | Dans ton chat Twitch : `/mod <nom du compte viewer>` | — |
| ☐ | 10 | Viewer (maintenant mod) | Recharger la chaîne, envoyer une demande | Fiche « Via : extension Twitch · mod (identité non partagée) » ; lien « Partager mon pseudo » visible |
| ☐ | 11 | Mod | **Partager mon pseudo** → accepter dans la fenêtre Twitch ; attendre 1 min ; redemander | La fiche affiche son pseudo ; le lien de partage disparaît |
| ☐ | 12 | Streamer | `/unmod <compte viewer>` ; le viewer recharge | La zone de demande disparaît |
| ☐ | 13 | TRN | Arrêter le service (Ctrl+C), le relancer, cliquer sur les boutons d'une ancienne fiche et du panneau | Les boutons fonctionnent encore |
| ☐ | 14 | — | Ouvrir `BASE_URL/admin` → mot de passe `ADMIN_PASSWORD` | Changements de statut et compteurs |
| ☐ | 15 | Viewer | Ouvrir ta chaîne **sur l'application mobile Twitch** | Le panneau s'affiche-t-il ? *(point à documenter, pas un échec)* |

À noter pendant les tests (pour la suite) : clarté des textes du panneau, délai de mise à jour du statut
acceptable ou non, nombre de clics de l'installation côté streamer, affichage mobile.

---

## Partie 9 — Les fois suivantes (2 min)

À chaque session de test :
1. Terminal 1 : `ngrok http 8000` (même domaine qu'avant : rien à reconfigurer).
2. Terminal 2, dans le dossier du projet :
   - Windows : `.venv\Scripts\Activate.ps1` puis `python -m acces_trn`
   - macOS : `source .venv/bin/activate` puis `python -m acces_trn`
3. Pour arrêter : **Ctrl+C** dans chaque terminal.

Les données (statut, chaînes inscrites, demandes, journal) sont conservées dans `data/acces_trn.sqlite3`.
Pour repartir de zéro : arrêter le service et supprimer ce fichier (il faudra refaire `/chaine ajouter`
et `/panneau-statut`).

Si tu modifies les fichiers du dossier `extension/` ou `BASE_URL` : refaire `python -m acces_trn.package_extension`,
puis, dans la console Twitch : onglet **Status** → revenir en **Local Test**, onglet **Files** → téléverser le
nouveau zip, puis **Move to Hosted Test** à nouveau. (Si la console ne le permet pas, créer une nouvelle
version 0.0.2 et refaire les onglets Asset Hosting, Capabilities, Access et Files.)

---

## Facultatif — Google Sheets (10 min)

Suivre [`integrations/google-sheets/README.md`](../integrations/google-sheets/README.md), remplir
`SHEETS_WEBHOOK_URL` et `SHEETS_WEBHOOK_SECRET` dans `.env`, relancer le service. Tous les événements
(y compris ceux d'avant) arrivent dans l'onglet « Événements » de la feuille.

---

## Dépannage

| Symptôme | Piste |
|---|---|
| `python` n'est pas reconnu (Windows) | Python installé sans « Add to PATH » : relancer l'installateur → *Modify* ; ou utiliser `py` au lieu de `python` |
| `pip install` échoue | Environnement non activé (`(.venv)` absent) ; ou Python trop ancien (`python --version`) |
| « Erreur de configuration : … » au démarrage | Corriger la ligne indiquée dans `.env` (espace, valeur vide, clé trop courte) |
| Le bot reste hors ligne / « Improper token » | Jeton du bot mal copié : *Reset Token* et recopier |
| `/panneau-statut` n'apparaît pas | Scope `applications.commands` manquant à l'invitation (refaire 4.6 étape 4) ; recharger Discord |
| « Réservé aux TRN » | Rôle TRN non attribué à toi, ou mauvais `DISCORD_ROLE_ID` |
| Rien dans `#demandes-trn` | Le bot n'a pas accès au salon privé (4.7) ; mauvais `DISCORD_REQUESTS_CHANNEL_ID` |
| Pas de mention @TRN | Permission *Mention Everyone* du bot, ou rôle TRN → « Autoriser tout le monde à @mentionner ce rôle » |
| `/chaine ajouter` : erreur Twitch | `TWITCH_CLIENT_ID` / `TWITCH_CLIENT_SECRET` (Client ID et **Client Secret** de l'extension, pas l'Extension Secret) |
| La console Twitch refuse de créer l'extension | 2FA du compte streamer pas activée (5.2) ; recharger la console |
| Panneau bloqué sur « Chargement… » | ngrok arrêté ? Domaine exact dans *Allowlist for URL Fetching Domains* ? Zip refait après un changement de `BASE_URL` ? Ouvrir la console du navigateur (F12) pour voir l'erreur |
| Panneau : pas de zone de demande pour le streamer | Chaîne pas inscrite : `/chaine liste` dans Discord |
| F12 : « jeton invalide » (401) | `EXTENSION_SECRET` ou `EXTENSION_CLIENT_ID` ne correspond pas ; relancer le service après correction |
| Le pseudo du mod reste masqué | *Request Identity Link* non activé ; après l'avoir activé, désinstaller puis réinstaller l'extension |
| Page d'avertissement ngrok | Normal avec le compte gratuit : **Visit Site**. Le panneau l'évite automatiquement |
| ngrok : « ERR_NGROK_8012 » / « failed to establish a connection » | Le service n'est pas démarré (6.2) |

---

## Annexe — Commande chat `!trn` (désactivée)

Désactivée tant que `BOT_SETUP_KEY` est vide. Elle demande en plus un compte Twitch dédié au bot **avec
téléphone vérifié** (chuchotements). Instructions dans le [README](../README.md), section « Commande chat ».
