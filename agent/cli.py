import argparse
import json
import webbrowser

from . import ideas, render, script_gen, store, tts
from .config import ensure_dirs

STATUS_LABELS = {
    "idea": "idée (pas de script)",
    "script": "script prêt (à renderer)",
    "audio": "voix off + sous-titres prêts (à renderer)",
    "rendered": "vidéo prête (à valider)",
    "ready": "validé, prêt à publier manuellement",
}


def cmd_ideas(args):
    ensure_dirs()
    items = ideas.generate_ideas(args.niche, args.count)
    print(f"\n{len(items)} idées générées pour la niche '{args.niche}' :\n")
    for it in items:
        print(f"  [{it['id']}] {it['idea']}")
    print("\nÉtape suivante : python -m agent script <idea_id>")


def cmd_script(args):
    script = script_gen.generate_script(args.id)
    item = store.get(args.id)
    print(f"\nScript pour [{args.id}] :\n")
    print(f"  Hook : {script['hook']}\n")
    for i, seg in enumerate(script["segments"], 1):
        print(f"  {i}. {seg}")
    print(f"\n  Caption : {script['caption']}")
    print(f"  Hashtags : {' '.join(script['hashtags'])}")
    print("\nÉtape suivante : python -m agent render " + args.id)


def cmd_render(args):
    item = store.get(args.id)
    if not item or not item.get("script"):
        raise SystemExit("Pas de script. Lance d'abord : python -m agent script " + args.id)
    if not item.get("audio"):
        print("Génération de la voix off et des sous-titres...")
        tts.generate_voiceover(args.id)
        item = store.get(args.id)
    print("Rendu de la vidéo (ffmpeg)...")
    video = render.render_video(args.id, item)
    store.update(args.id, video=video, status="rendered")
    print(f"Vidéo prête : {video}")
    print("\nÉtape suivante : vérifie la vidéo puis python -m agent ready " + args.id)


def cmd_list(args):
    items = store.all_items()
    if not items:
        print("File vide. Commence par : python -m agent ideas --niche \"ta niche\"")
        return
    print(f"\n{'ID':<10} {'STATUT':<45} IDÉE")
    for it in items:
        print(f"{it['id']:<10} {STATUS_LABELS[it['status']]:<45} {it['idea'][:50]}")


def cmd_ready(args):
    item = store.get(args.id)
    if not item:
        raise SystemExit("ID inconnu : " + args.id)
    if item["status"] != "rendered":
        raise SystemExit("La vidéo doit être rendue d'abord (statut actuel : " + item["status"] + ")")
    store.update(args.id, status="ready")
    script = item["script"]
    print("\n=== KIT DE PUBLICATION ===")
    print(f"Vidéo : {item['video']}")
    print("\nCaption à copier dans TikTok :")
    print(f"  {script['caption']}")
    print(f"  {' '.join(script['hashtags'])}")
    print("\nOuvre le dossier et téléverse video.mp4 dans l'app TikTok.")
    try:
        import pathlib

        webbrowser.open(pathlib.Path(item["video"]).parent.as_uri())
    except Exception:
        pass


def main():
    parser = argparse.ArgumentParser(prog="agent", description="Agent de contenu TikTok semi-automatique")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("ideas", help="générer des idées")
    p.add_argument("--niche", required=True)
    p.add_argument("--count", type=int, default=5)
    p.set_defaults(func=cmd_ideas)

    p = sub.add_parser("script", help="générer le script d'une idée")
    p.add_argument("id")
    p.set_defaults(func=cmd_script)

    p = sub.add_parser("render", help="voix off + sous-titres + vidéo")
    p.add_argument("id")
    p.set_defaults(func=cmd_render)

    p = sub.add_parser("list", help="voir la file d'attente")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("ready", help="valider et afficher le kit de publication")
    p.add_argument("id")
    p.set_defaults(func=cmd_ready)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
