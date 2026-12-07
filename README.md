# TikTok Content Agent

Agent de création de contenu TikTok **semi-automatique** : il génère idées, scripts, voix off, sous-titres et une vidéo verticale 1080x1920 prête à publier. Tu valides chaque étape et tu publies toi-même (conforme aux règles TikTok, aucun login automatisé).

## Fonctionnement

1. `ideas` — génère des idées de vidéos pour ta niche
2. `script` — génère un script structuré (hook + segments + caption + hashtags)
3. `render` — voix off (TTS) + sous-titres + vidéo MP4 verticale
4. `list` — file d'attente des contenus avec leur statut
5. `ready` — marque un contenu comme validé et affiche le kit de publication (caption + hashtags à copier dans TikTok)

## Installation

Prérequis : Python 3.10+ et ffmpeg installé sur la machine (Linux : `sudo apt install ffmpeg`, macOS : `brew install ffmpeg`, Windows : `winget install ffmpeg`).

```bash
cd tiktok-agent
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Ajoute ta clé API Mistral dans `.env` (https://console.mistral.ai) pour la génération de scripts par IA. Sans clé, l'agent utilise un générateur de templates hors-ligne.

## Utilisation

```bash
python -m agent ideas --niche "finance personnelle" --count 5
python -m agent script <idea_id>
python -m agent render <idea_id>
python -m agent list
python -m agent ready <idea_id>
```

Le rendu utilise `assets/bg.jpg` (ou `.mp4`) comme fond si présent, sinon un fond dégradé est généré. Les sous-titres sont incrustés avec la police libre `assets/fonts/DejaVuSans.ttf` (licence DejaVu) ; tu peux la remplacer par un autre `.ttf` de ton choix.

## Limites connues

- La publication reste manuelle : tu télécharges la vidéo depuis `out/` et tu la postes dans l'app TikTok.
- La voix off TTS est une voix de synthèse ; TikTok exige de l'indiquer quand c'est du contenu parlé.
- Le rendu nécessite ffmpeg binaire sur la machine (le package `imageio-ffmpeg` est utilisé comme fallback automatique).
