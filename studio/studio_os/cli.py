"""Unified CLI entrypoint (`uv run studio <command>`) for Fokus Kreator v3 Lean."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from studio_os.core import STUDIO_ROOT
from studio_os.episodes import (
    VALID_ASPECT_RATIOS,
    VALID_STATUSES,
    create_episode,
    draft_story_ai,
    list_episodes,
    load_episode,
    mark_status,
)
from studio_os.presets import DEFAULT_STYLE_PRESET, list_presets
from studio_os.prompt_pack import export_episode

TOOLS_DIR = STUDIO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))


def _print_output(data: object, as_json: bool) -> None:
    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False))


def main(argv: list[str] | None = None) -> int:
    """Dispatch `studio <subcommand> [args...]` for v3 Lean workflow."""
    args_in = list(sys.argv[1:] if argv is None else argv)
    if not args_in or args_in[0] in {"-h", "--help"}:
        print(
            "Fokus Kreator v3 Lean — Story-First Sequential Video Prompt Studio\n"
            "Usage: uv run studio <command> [args...]\n\n"
            "Commands:\n"
            "  doctor     Check Python 3.12, uv, presets, schemas, and optional Gemini\n"
            "  presets    List style and character presets\n"
            "  new        Create a new episode (episode.json + Reference Sheet #00)\n"
            "  list       List existing episodes\n"
            "  show       Inspect an episode JSON\n"
            "  draft-ai   Draft cohesive story, characters, and scene prompts via Gemini\n"
            "  export     Compile and export prompts.md + prompts.html\n"
            "  mark       Update status (pending|copied|done) for S00 or S01..SNN"
        )
        return 0

    cmd, rest = args_in[0], args_in[1:]

    if cmd == "doctor":
        import doctor

        return doctor.main(rest)

    if cmd == "presets":
        p = argparse.ArgumentParser(prog="studio presets")
        p.add_argument("--kind", choices=["style", "character"], default=None)
        p.add_argument("--presets-dir", type=Path, default=None)
        p.add_argument("--json", action="store_true", help="Output JSON array")
        parsed = p.parse_args(rest)
        items = list_presets(presets_dir=parsed.presets_dir, kind=parsed.kind)
        if parsed.json:
            print(json.dumps(items, indent=2, ensure_ascii=False))
        else:
            for item in items:
                print(f"[{item.get('kind', '?'):9}] {item.get('id'):20} — {item.get('name')} ({item.get('tagline')})")
        return 0

    if cmd == "new":
        p = argparse.ArgumentParser(prog="studio new")
        p.add_argument("--id", required=True, dest="episode_id", help="Episode ID (e.g. ep01_demo)")
        p.add_argument("--title", default="", help="Episode title")
        p.add_argument("--topic", default="", help="Core story/topic")
        p.add_argument("--style", default=DEFAULT_STYLE_PRESET, help="Style preset ID")
        p.add_argument("--aspect", choices=VALID_ASPECT_RATIOS, default="16:9")
        p.add_argument("--genre", default="edukasi")
        p.add_argument("--custom-genre", default="")
        p.add_argument("--length", choices=["ringkas", "sedang", "padat"], default="sedang")
        p.add_argument("--duration", type=int, default=60)
        p.add_argument("--scenes", type=int, default=None)
        p.add_argument("--char", action="append", dest="characters", default=None, help="Character preset ID (repeatable)")
        p.add_argument("--env", default="", help="Consistent environment description")
        p.add_argument("--episodes-dir", type=Path, default=None)
        p.add_argument("--presets-dir", type=Path, default=None)
        p.add_argument("--json", action="store_true")
        parsed = p.parse_args(rest)
        ep = create_episode(
            parsed.episode_id,
            title=parsed.title,
            topic=parsed.topic,
            style_preset=parsed.style,
            aspect_ratio=parsed.aspect,
            genre=parsed.genre,
            custom_genre_prompt=parsed.custom_genre,
            story_length=parsed.length,
            target_duration_sec=parsed.duration,
            num_scenes=parsed.scenes,
            character_presets=parsed.characters,
            environment=parsed.env,
            episodes_dir=parsed.episodes_dir,
            presets_dir=parsed.presets_dir,
        )
        _print_output(ep, parsed.json)
        return 0

    if cmd == "list":
        p = argparse.ArgumentParser(prog="studio list")
        p.add_argument("--episodes-dir", type=Path, default=None)
        p.add_argument("--json", action="store_true")
        parsed = p.parse_args(rest)
        items = list_episodes(episodes_dir=parsed.episodes_dir)
        if parsed.json:
            print(json.dumps(items, indent=2, ensure_ascii=False))
        else:
            if not items:
                print("No episodes found.")
            for item in items:
                print(
                    f"{item['episode_id']:24} | {item['style_preset']:16} | {item['aspect_ratio']} | "
                    f"{item['done_count']}/{item['scene_count']} done | {item['title']}"
                )
        return 0

    if cmd == "show":
        p = argparse.ArgumentParser(prog="studio show")
        p.add_argument("episode_id")
        p.add_argument("--episodes-dir", type=Path, default=None)
        p.add_argument("--json", action="store_true")
        parsed = p.parse_args(rest)
        ep = load_episode(parsed.episode_id, episodes_dir=parsed.episodes_dir)
        _print_output(ep, parsed.json)
        return 0

    if cmd == "draft-ai":
        p = argparse.ArgumentParser(prog="studio draft-ai")
        p.add_argument("episode_id")
        p.add_argument("--topic-note", default="")
        p.add_argument("--genre", default=None)
        p.add_argument("--custom-genre", default=None)
        p.add_argument("--duration", type=int, default=None)
        p.add_argument("--length", choices=["ringkas", "sedang", "padat"], default=None)
        p.add_argument("--scenes", type=int, default=None)
        p.add_argument("--env-file", type=Path, default=None)
        p.add_argument("--episodes-dir", type=Path, default=None)
        p.add_argument("--presets-dir", type=Path, default=None)
        p.add_argument("--json", action="store_true")
        parsed = p.parse_args(rest)
        res = draft_story_ai(
            parsed.episode_id,
            topic_note=parsed.topic_note,
            genre=parsed.genre,
            custom_genre_prompt=parsed.custom_genre,
            target_duration_sec=parsed.duration,
            story_length=parsed.length,
            num_scenes=parsed.scenes,
            env_file=parsed.env_file,
            episodes_dir=parsed.episodes_dir,
            presets_dir=parsed.presets_dir,
        )
        _print_output(res, parsed.json)
        return 0

    if cmd == "export":
        p = argparse.ArgumentParser(prog="studio export")
        p.add_argument("episode_id")
        p.add_argument("--episodes-dir", type=Path, default=None)
        p.add_argument("--presets-dir", type=Path, default=None)
        p.add_argument("--json", action="store_true")
        parsed = p.parse_args(rest)
        res = export_episode(
            parsed.episode_id,
            episodes_dir=parsed.episodes_dir,
            presets_dir=parsed.presets_dir,
        )
        summary = {
            "episode_id": res["episode_id"],
            "prompts_md": res["prompts_md"],
            "prompts_html": res["prompts_html"],
            "item_count": res["item_count"],
        }
        _print_output(summary, parsed.json)
        return 0

    if cmd == "mark":
        p = argparse.ArgumentParser(prog="studio mark")
        p.add_argument("episode_id")
        p.add_argument("target_id", help="S00 (Reference Sheet) or scene ID like S01")
        p.add_argument("status", choices=VALID_STATUSES)
        p.add_argument("--episodes-dir", type=Path, default=None)
        p.add_argument("--json", action="store_true")
        parsed = p.parse_args(rest)
        ep = mark_status(
            parsed.episode_id,
            parsed.target_id,
            parsed.status,
            episodes_dir=parsed.episodes_dir,
        )
        _print_output(
            {
                "episode_id": ep["episode_id"],
                "target_id": parsed.target_id.upper(),
                "status": parsed.status,
                "updated_at": ep["updated_at"],
            },
            parsed.json,
        )
        return 0

    print(f"Unknown studio command: {cmd}. Run `uv run studio --help`.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
