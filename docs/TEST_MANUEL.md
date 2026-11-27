# Test manuel — extension Twitch + Discord de test

But : faire les premières validations avec **ton serveur Discord de test** et **ton compte Twitch de test**,
le service tournant sur ton ordinateur.

Ce qu'on valide :
- les TRN changent leur statut dans Discord ;
- le panneau de l'extension affiche ce statut à tout le monde ;
- le streamer et les mods (et eux seulement) envoient une demande depuis le panneau ;
- la demande arrive dans Discord ; le délai de 10 minutes s'applique ; tout est enregistré.

Durée : environ 1 h 30 la première fois.

**Il te faut :**
- un ordinateur avec Python 3.11+ et Git ;
- un **serveur Discord de test** (que tu crées) ;
- un **compte Twitch de test** qui joue le **streamer** ;
- idéalement un **2ᵉ compte Twitch** pour jouer un viewer, puis un mod ;
- un compte **ngrok** gratuit (tunnel HTTPS : Twitch doit pouvoir joindre ton ordinateur).

Pas besoin de compte bot Twitch ni de téléphone vérifié : la commande `!trn` n'est pas utilisée ici.

---

## Étape 1 — Installer le projet (10 min)

```bash
git clone <dépôt> acces-trn && cd acces-trn
git checkout claude/twitch-discord-moderation-bot-c1zyk7
python -m venv .venv
source .venv/bin/activate            # Windows : .venv\Scripts\activate
pip install -e ".[dev]"
pytest                               # doit finir par « passed »
cp .env.example .env                 # Windows : copy .env.example .env
```

Dans `.env`, remplir :
```
SECRET_KEY=<résultat de : python -c "import secrets; print(secrets.token_urlsafe(48))">
AUTH_MODE=password
ADMIN_PASSWORD=<12 caractères ou plus>
DESTINATION_URL=https://discord.gg/<invitation vers ton serveur de test>
REQUEST_COOLDOWN_MINUTES=1           # 1 minute au lieu de 10, pour tester plus vite
```
Laisser `BOT_SETUP_KEY` **vide** : la commande chat reste désactivée.

## Étape 2 — Tunnel HTTPS avec ngrok (10 min)

1. Créer un compte sur <https://ngrok.com>, installer ngrok et le connecter à ton compte
   (`ngrok config add-authtoken …`, indiqué sur leur site).
2. Dans le tableau de bord ngrok, réserver ton **domaine gratuit fixe** (ex. `ton-nom.ngrok-free.app`).
3. Dans un terminal séparé, laisser tourner :
   ```bash
   ngrok http --url=ton-nom.ngrok-free.app 8000
   ```
4. Dans `.env` : `BASE_URL=https://ton-nom.ngrok-free.app`

## Étape 3 — Serveur Discord de test (15 min)

1. Créer un serveur « TRN test ».
2. Paramètres utilisateur → Avancés → activer le **Mode développeur**.
3. Créer un rôle **TRN** et te l'attribuer.
4. Créer deux salons **privés** (visibles par le rôle TRN) : `#statut-trn` et `#demandes-trn`.
5. Créer le bot : <https://discord.com/developers/applications> → **New Application** (« Accès TRN test »)
   - onglet **Bot** → **Reset Token** → copier dans `DISCORD_BOT_TOKEN` (aucun *Privileged Intent* à activer) ;
   - onglet **OAuth2 → URL Generator** : scopes `bot` + `applications.commands` ; permissions *View Channels*,
     *Send Messages*, *Embed Links*, *Read Message History*, *Mention Everyone* ; ouvrir l'URL et choisir ton serveur.
6. Dans chacun des deux salons privés : *Modifier le salon → Permissions* → ajouter le **bot**.
7. Copier les identifiants (clic droit → *Copier l'identifiant*) dans `.env` :
   ```
   DISCORD_GUILD_ID=<le serveur>
   DISCORD_ROLE_ID=<le rôle TRN>                 (Paramètres du serveur → Rôles)
   DISCORD_REQUESTS_CHANNEL_ID=<#demandes-trn>
   ```

## Étape 4 — Créer l'extension Twitch (20 min)

Connecté avec **ton compte Twitch de test** (le streamer) :

1. <https://dev.twitch.tv/console/extensions> → **Create Extension**.
   - Nom : « Acces TRN test » (doit être unique sur Twitch) · Type : **Panel** · **Create Extension Version**.
2. Onglet **Asset Hosting** : *Panel Viewer Path* = `panel.html` · *Panel Height* = `500` → **Save**.
3. Onglet **Capabilities** :
   - *Allowlist for URL Fetching Domains* : `https://ton-nom.ngrok-free.app`
   - *Request Identity Link* : **activé** (permet au mod de partager son pseudo)
   - **Save**.
4. Onglet **Access** → *Testing Account Allowlist* : ajouter ton compte streamer et ton 2ᵉ compte → **Save**.
5. En haut : **Extension Settings** → copier dans `.env` :
   ```
   EXTENSION_CLIENT_ID=<Client ID>
   EXTENSION_SECRET=<Extension Secret>           (bouton Show ou Create)
   TWITCH_CLIENT_ID=<le même Client ID>
   TWITCH_CLIENT_SECRET=<Client Secret>          (sert à retrouver les chaînes ; bouton New Secret si besoin)
   ```
   L'extension sert aussi d'application Twitch : pas besoin d'en créer une autre.

## Étape 5 — Lancer le service et téléverser le panneau (10 min)

1. Lancer le service (le tunnel ngrok doit tourner) :
   ```bash
   python -m acces_trn
   ```
   Le terminal doit afficher `Bot Discord connecté en tant que …`.
   Vérifier `https://ton-nom.ngrok-free.app` dans le navigateur (cliquer « Visit Site » si ngrok l'affiche).
2. Dans un autre terminal (même dossier, environnement activé) :
   ```bash
   python -m acces_trn.package_extension
   ```
   → crée `dist/extension.zip` déjà configuré avec ton adresse.
3. Console Twitch → ton extension → onglet **Files** → *Upload Version Assets* → `dist/extension.zip`.
4. Onglet **Status** → **Move to Hosted Test**.

## Étape 6 — Brancher Discord et ta chaîne (5 min)

1. Discord, dans `#statut-trn` : `/panneau-statut`, puis épingler le message.
2. `/chaine ajouter <nom de ta chaîne de test>` → le bot confirme.
3. Twitch : console → ton extension → **View on Twitch and Install** → **Installer** →
   **Mes extensions** → **Activer** → **Panneau 1**.
4. Ouvrir ta chaîne : le panneau apparaît sous le stream (section « À propos »). Pas besoin d'être en direct.

## Étape 7 — Scénarios de validation

Coche au fur et à mesure.

| ✓ | # | Qui | Action | Résultat attendu |
|---|---|---|---|---|
| ☐ | 1 | TRN | Discord : clic **🔴 Hors ligne** | Panneau Discord rouge ; la page `BASE_URL` affiche « TRN hors ligne » |
| ☐ | 2 | Streamer | Ouvrir ta chaîne | Panneau : « TRN hors ligne » + zone « Réservé au streamer et aux mods » |
| ☐ | 3 | TRN | Discord : clic **🟢 Disponible** | Le panneau Twitch passe au vert en moins d'une minute (ou en rechargeant) |
| ☐ | 4 | Streamer | Panneau : message « test 1 » → **Demander un·e TRN** | Panneau : « ✅ Demande transmise » ; fiche dans `#demandes-trn` **avec mention @TRN**, « Via : extension Twitch · <ta chaîne> » ; **rien dans le chat** |
| ☐ | 5 | TRN | Discord : **Je m'en occupe** | Fiche verte avec ton nom ; un 2ᵉ clic répond « déjà prise en charge » |
| ☐ | 6 | Streamer | Redemander tout de suite | « ⏳ … Attends 1 minute » ; **aucune** nouvelle fiche |
| ☐ | 7 | TRN + streamer | **🔴 Hors ligne**, attendre 1 min, redemander | « ⚠️ Aucun·e TRN n'est disponible » + ressources ; fiche « (aucun TRN en service) » **sans mention** |
| ☐ | 8 | Viewer (2ᵉ compte) | Ouvrir ta chaîne | Statut visible, **pas** de zone de demande |
| ☐ | 9 | Streamer | Dans ton chat : `/mod <2ᵉ compte>` | — |
| ☐ | 10 | Mod (2ᵉ compte) | Recharger la chaîne, envoyer une demande | Fiche « Via : extension Twitch · mod (identité non partagée) » ; lien « Partager mon pseudo » visible |
| ☐ | 11 | Mod | **Partager mon pseudo** → accepter, attendre 1 min, redemander | La fiche affiche son pseudo Twitch ; le lien de partage disparaît |
| ☐ | 12 | Streamer | `/unmod <2ᵉ compte>` ; le 2ᵉ compte recharge | La zone de demande disparaît |
| ☐ | 13 | TRN | Arrêter le service (Ctrl+C), relancer, cliquer sur les boutons d'une ancienne fiche et du panneau | Les boutons fonctionnent encore |
| ☐ | 14 | TRN | Régler `DEFAULT_DURATION_HOURS=1`, relancer, puis cliquer **🟢** et attendre 1 h | Retour automatique à 🔴 dans Discord et dans le panneau |
| ☐ | 15 | — | Ouvrir `BASE_URL/admin` (mot de passe `ADMIN_PASSWORD`) | Changements de statut et compteurs visibles |

Le journal complet est dans la table `events` du fichier `data/acces_trn.sqlite3`
(ou dans le Google Sheets, étape facultative ci-dessous).

## Étape facultative — Google Sheets (10 min)

Suivre [`integrations/google-sheets/README.md`](../integrations/google-sheets/README.md), remplir
`SHEETS_WEBHOOK_URL` et `SHEETS_WEBHOOK_SECRET`, relancer. Les événements des scénarios (y compris ceux
d'avant) arrivent dans l'onglet « Événements » : `statut_change`, `demande_envoyee`, `demande_bloquee_delai`,
`demande_sans_trn`, `demande_refusee`, `demande_prise_en_charge`, `chaine_ajoutee`.

## À noter pendant les tests (pour la suite du projet)

- Le panneau sur **téléphone** (application Twitch) : s'affiche-t-il ?
- Le texte du panneau est-il clair pour un mod qui ne connaît pas les TRN ?
- Le délai de mise à jour du statut (≤ 1 min) est-il acceptable ?
- Combien de clics a demandé l'installation côté streamer ?

## En cas de problème

| Symptôme | Piste |
|---|---|
| `/panneau-statut` n'apparaît pas | Le bot a-t-il le scope `applications.commands` ? Relancer, attendre 1 min, Ctrl+R dans Discord |
| « Réservé aux TRN » | Rôle TRN non attribué, ou mauvais `DISCORD_ROLE_ID` |
| Rien dans `#demandes-trn` | Le bot voit-il ce salon privé ? Bon `DISCORD_REQUESTS_CHANNEL_ID` ? |
| Pas de mention @TRN | Permission *Mention Everyone* du bot, ou rôle TRN mentionnable |
| `/chaine ajouter` : erreur Twitch | `TWITCH_CLIENT_ID` / `TWITCH_CLIENT_SECRET` (Client ID et **Client Secret** de l'extension) |
| Panneau bloqué sur « Chargement… » | Tunnel ngrok arrêté ? Domaine dans l'*Allowlist* ? Zip refait après changement de `BASE_URL` ? Console du navigateur (F12) |
| Panneau : pas de zone de demande pour le streamer | Chaîne pas inscrite (`/chaine liste`) |
| « jeton invalide » (F12) | `EXTENSION_SECRET` ou `EXTENSION_CLIENT_ID` ne correspond pas ; relancer le service après modification |
| Le pseudo du mod reste masqué | *Request Identity Link* activé ? Désinstaller / réinstaller l'extension sur la chaîne après l'avoir activé |
| Page d'avertissement ngrok | Normal avec le compte gratuit : « Visit Site ». Le panneau l'évite automatiquement |

---

## Annexe — Commande chat `!trn` (facultative)

Désactivée tant que `BOT_SETUP_KEY` est vide. Pour l'essayer plus tard : compte Twitch dédié au bot
**avec téléphone vérifié** (chuchotements), `BOT_SETUP_KEY` dans `.env`, redirection
`<BASE_URL>/auth/twitch/callback` dans l'extension (*OAuth Redirect URL*), puis
`<BASE_URL>/bot/autoriser?cle=<BOT_SETUP_KEY>` en se connectant avec le compte du bot, et `/mod <bot>`
dans le chat. Le bot efface la commande et répond uniquement par chuchotement.
