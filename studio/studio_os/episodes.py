"""Episode story planning, persistence, and AI drafting for Fokus Kreator v3 Lean."""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from studio_os.core import STUDIO_ROOT, EnvVault, atomic_write_json, now_iso, resolve_safe_path
from studio_os.presets import DEFAULT_STYLE_PRESET, load_preset

EPISODE_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$")
SCENE_ID_RE = re.compile(r"^S[0-9]{2,}$")
VALID_STATUSES: tuple[str, ...] = ("pending", "copied", "done")
VALID_ASPECT_RATIOS: tuple[str, ...] = ("16:9", "9:16")

_ALLOWED_ROOT_KEYS = frozenset(
    {
        "schema_version",
        "episode_id",
        "title",
        "topic",
        "genre",
        "custom_genre_prompt",
        "style_preset",
        "aspect_ratio",
        "story_length",
        "target_duration_sec",
        "environment",
        "characters",
        "reference_sheet",
        "scenes",
        "ai_model",
        "created_at",
        "updated_at",
    }
)
_REQUIRED_ROOT_KEYS = frozenset(
    {
        "schema_version",
        "episode_id",
        "title",
        "style_preset",
        "aspect_ratio",
        "reference_sheet",
        "scenes",
        "created_at",
        "updated_at",
    }
)
_ALLOWED_CHAR_KEYS = frozenset({"id", "name", "role", "appearance", "preset_id"})
_ALLOWED_REF_KEYS = frozenset({"prompt", "negative_prompt", "status", "updated_at"})
_ALLOWED_SCENE_KEYS = frozenset(
    {
        "id",
        "title",
        "scene_type",
        "duration_sec",
        "narration",
        "visual_prompt",
        "camera_notes",
        "negative_prompt",
        "status",
        "updated_at",
    }
)
_VALID_STORY_LENGTHS = frozenset({"ringkas", "sedang", "padat"})
DEFAULT_GEMINI_MODELS: tuple[str, ...] = (
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite",
)

STORY_GENRES: list[dict[str, str]] = [
    {
        "id": "edukasi",
        "label": "Edukasi & Pengetahuan",
        "category": "Edukasi & Pengetahuan",
        "description": "ringkas, jelas, terstruktur, mudah dipahami pemula, dan menarik",
    },
    {
        "id": "sains_populer",
        "label": "Sains & Fakta Unik",
        "category": "Edukasi & Pengetahuan",
        "description": "penuh rasa ingin tahu, berbasis fakta menarik, dan analogi sederhana yang memukau",
    },
    {
        "id": "sejarah",
        "label": "Sejarah & Dokumenter",
        "category": "Edukasi & Pengetahuan",
        "description": "kronologis, dramatis, dan informatif seperti dokumenter sejarah singkat",
    },
    {
        "id": "tutorial",
        "label": "Tutorial & Tips Praktis",
        "category": "Edukasi & Pengetahuan",
        "description": "langkah demi langkah yang langsung bisa dipraktikkan, padat, dan aplikatif",
    },
    {
        "id": "ceria",
        "label": "Cerita Ceria & Kartun",
        "category": "Cerita & Fiksi",
        "description": "ceria, lucu, ringan, dan ekspresif seperti cerita kartun",
    },
    {
        "id": "dongeng",
        "label": "Dongeng & Moral Anak",
        "category": "Cerita & Fiksi",
        "description": "hangat, mengalir seperti dongeng anak dengan pesan moral yang jelas",
    },
    {
        "id": "misteri",
        "label": "Misteri & Forensik",
        "category": "Cerita & Fiksi",
        "description": "penuh ketegangan ringan, investigatif, dan mengajak penonton menebak petunjuk",
    },
    {
        "id": "petualangan",
        "label": "Petualangan & Fantasi",
        "category": "Cerita & Fiksi",
        "description": "epik, imajinatif, penuh aksi eksplorasi dan keajaiban visual",
    },
    {
        "id": "tech_ai",
        "label": "Teknologi & AI",
        "category": "Bisnis, Tech & Opini",
        "description": "futuristik, tajam, membahas tren teknologi dan kecerdasan buatan secara membumi",
    },
    {
        "id": "bisnis_karir",
        "label": "Bisnis, Uang & Karir",
        "category": "Bisnis, Tech & Opini",
        "description": "strategis, relevan dengan dunia kerja atau usaha, fokus pada solusi nyata",
    },
    {
        "id": "opini_analisis",
        "label": "Opini & Deep Dive",
        "category": "Bisnis, Tech & Opini",
        "description": "analitis, argumentatif, membedah fenomena dari sudut pandang yang segar",
    },
    {
        "id": "berita_tren",
        "label": "Berita & Tren Terkini",
        "category": "Bisnis, Tech & Opini",
        "description": "cepat, aktual, to-the-point dengan hook pembuka yang kuat",
    },
    {
        "id": "komedi",
        "label": "Komedi & Sketsa",
        "category": "Sosial & Hiburan",
        "description": "jenaka, punchy, penuh plot twist lucu dan ekspresi kocak",
    },
    {
        "id": "motivasi",
        "label": "Motivasi & Pengembangan Diri",
        "category": "Sosial & Hiburan",
        "description": "inspiratif, menyentuh emosi, dan membangun semangat positif",
    },
    {
        "id": "vlog_relatable",
        "label": "Cerita Sehari-hari (Relatable)",
        "category": "Sosial & Hiburan",
        "description": "santai, akrab seperti cerita teman, dan dekat dengan keseharian penonton",
    },
    {
        "id": "review_rekomendasi",
        "label": "Review & Rekomendasi",
        "category": "Sosial & Hiburan",
        "description": "jujur, membandingkan pro-kontra dengan penjelasan visual yang jelas",
    },
    {
        "id": "custom",
        "label": "Kustom (Tulis Gaya Sendiri)",
        "category": "Kustom",
        "description": "gaya cerita khusus sesuai arahan kreator",
    },
]
STORY_GENRE_MAP: dict[str, dict[str, str]] = {g["id"]: g for g in STORY_GENRES}

_STORY_LENGTH_WPM: dict[str, tuple[str, int]] = {
    "ringkas": ("ringkas", 125),
    "pendek": ("ringkas", 125),
    "santuy": ("ringkas", 125),
    "sedang": ("sedang", 150),
    "normal": ("sedang", 150),
    "padat": ("padat", 175),
    "panjang": ("padat", 175),
    "cepat": ("padat", 175),
}


def validate_episode_id(episode_id: str) -> str:
    """Validate an episode identifier against path traversal and unsafe characters."""
    clean = str(episode_id or "").strip()
    if not EPISODE_ID_RE.match(clean):
        raise ValueError(f"Invalid episode_id {episode_id!r} (expected alphanumeric, _ or -)")
    return clean


def compute_pacing_plan(
    target_duration_sec: int = 60,
    story_length: str = "sedang",
    num_scenes: int | None = None,
) -> dict[str, Any]:
    """Compute target word budget and scene breakdown for a target duration (15..180s)."""
    dur = max(15, min(180, int(target_duration_sec or 60)))
    clean_len, wpm = _STORY_LENGTH_WPM.get(str(story_length or "sedang").strip().lower(), ("sedang", 150))
    total_words = max(20, round((dur / 60.0) * wpm))
    if num_scenes is not None and int(num_scenes) > 0:
        scenes = max(3, min(30, int(num_scenes)))
    else:
        scenes = max(3, min(24, round(dur / 7.5)))
    words_per_scene = max(6, round(total_words / scenes))
    sec_per_scene = max(1.0, round(dur / scenes, 1))
    return {
        "target_duration_sec": dur,
        "story_length": clean_len,
        "wpm": wpm,
        "num_scenes": scenes,
        "total_words": total_words,
        "words_per_scene": words_per_scene,
        "sec_per_scene": sec_per_scene,
    }


def _episodes_root(episodes_dir: Path | None = None) -> Path:
    return (episodes_dir or (STUDIO_ROOT / "episodes")).resolve()


def get_episode_path(episode_id: str, episodes_dir: Path | None = None) -> Path:
    """Return the safe path to `<episodes_dir>/<episode_id>/episode.json`."""
    clean_id = validate_episode_id(episode_id)
    return resolve_safe_path(_episodes_root(episodes_dir), f"{clean_id}/episode.json")


def _resolve_characters(
    character_presets: list[str] | None,
    presets_dir: Path | None,
) -> list[dict[str, Any]]:
    ids = list(character_presets or [])
    if not ids:
        try:
            default_char = load_preset("char-host-analyst", presets_dir=presets_dir, expected_kind="character")
            return [
                {
                    "id": str(default_char["id"]),
                    "name": str(default_char["name"]),
                    "role": str(default_char.get("role") or "Main character"),
                    "appearance": str(default_char.get("appearance") or default_char.get("prompt_modifier") or ""),
                    "preset_id": str(default_char["id"]),
                }
            ]
        except FileNotFoundError:
            return [
                {
                    "id": "char-host",
                    "name": "Narrator Host",
                    "role": "Lead narrator",
                    "appearance": "modern studio host in dark utility jacket with clean lighting",
                    "preset_id": None,
                }
            ]

    resolved: list[dict[str, Any]] = []
    for char_id in ids:
        data = load_preset(char_id, presets_dir=presets_dir, expected_kind="character")
        resolved.append(
            {
                "id": str(data["id"]),
                "name": str(data["name"]),
                "role": str(data.get("role") or "Character"),
                "appearance": str(data.get("appearance") or data.get("prompt_modifier") or data["name"]),
                "preset_id": str(data["id"]),
            }
        )
    return resolved


def create_episode(
    episode_id: str,
    *,
    title: str = "",
    topic: str = "",
    style_preset: str = DEFAULT_STYLE_PRESET,
    aspect_ratio: str = "16:9",
    genre: str = "edukasi",
    custom_genre_prompt: str = "",
    story_length: str = "sedang",
    target_duration_sec: int = 60,
    num_scenes: int | None = None,
    character_presets: list[str] | None = None,
    environment: str = "",
    episodes_dir: Path | None = None,
    presets_dir: Path | None = None,
) -> dict[str, Any]:
    """Create a new v3 Lean episode.json with starter scenes and Reference Sheet #00."""
    clean_id = validate_episode_id(episode_id)
    if aspect_ratio not in VALID_ASPECT_RATIOS:
        raise ValueError(f"Invalid aspect_ratio {aspect_ratio!r} (expected one of {VALID_ASPECT_RATIOS})")

    ep_path = get_episode_path(clean_id, episodes_dir=episodes_dir)
    if ep_path.exists():
        raise FileExistsError(f"Episode already exists: {clean_id}")

    preset = load_preset(style_preset, presets_dir=presets_dir, expected_kind="style")
    plan = compute_pacing_plan(
        target_duration_sec=target_duration_sec,
        story_length=story_length,
        num_scenes=num_scenes,
    )
    characters = _resolve_characters(character_presets, presets_dir)
    clean_title = title.strip() or clean_id.replace("_", " ").replace("-", " ").title()
    clean_topic = topic.strip() or clean_title
    clean_env = environment.strip() or f"cohesive cinematic studio set tailored to {clean_topic}"
    ts = now_iso()

    char_names = ", ".join(c["name"] for c in characters)
    scenes: list[dict[str, Any]] = []
    total_scenes = plan["num_scenes"]
    for idx in range(1, total_scenes + 1):
        if idx == 1:
            stype = "hook"
            stitle = "Pembuka & Hook Utama"
            cam = "Medium close-up push-in, eye-level, smooth steady motion"
        elif idx == total_scenes:
            stype = "takeaway"
            stitle = "Kesimpulan & Pesan Kunci"
            cam = "Slow pull-back hero framing, balanced composition"
        elif idx % 2 == 0:
            stype = "spotlight"
            stitle = f"Penjelasan Inti {idx - 1}"
            cam = "Medium wide two-beat framing, subtle parallax pan"
        else:
            stype = "diagram"
            stitle = f"Visualisasi Alur {idx - 1}"
            cam = "Clean three-quarter establishing angle with clear focal point"

        scenes.append(
            {
                "id": f"S{idx:02d}",
                "title": stitle,
                "scene_type": stype,
                "duration_sec": plan["sec_per_scene"],
                "narration": f"Adegan {idx} membahas {clean_topic} ({stitle.lower()}).",
                "visual_prompt": (
                    f"{char_names} in {clean_env}, illustrating {stitle.lower()} about {clean_topic}, "
                    "clear focal action, expressive posture"
                ),
                "camera_notes": cam,
                "negative_prompt": str(preset.get("negative_prompt") or ""),
                "status": "pending",
                "updated_at": ts,
            }
        )

    episode: dict[str, Any] = {
        "schema_version": "3.0",
        "episode_id": clean_id,
        "title": clean_title,
        "topic": clean_topic,
        "genre": str(genre or "edukasi").strip() or "edukasi",
        "custom_genre_prompt": str(custom_genre_prompt or "").strip(),
        "style_preset": str(preset["id"]),
        "aspect_ratio": aspect_ratio,
        "story_length": plan["story_length"],
        "target_duration_sec": plan["target_duration_sec"],
        "environment": clean_env,
        "characters": characters,
        "reference_sheet": {
            "prompt": "",
            "negative_prompt": str(preset.get("negative_prompt") or ""),
            "status": "pending",
            "updated_at": ts,
        },
        "scenes": scenes,
        "ai_model": None,
        "created_at": ts,
        "updated_at": ts,
    }

    from studio_os.prompt_pack import build_reference_prompt

    episode["reference_sheet"]["prompt"] = build_reference_prompt(episode, preset)
    atomic_write_json(ep_path, episode)
    return episode


def load_episode(episode_id: str, *, episodes_dir: Path | None = None) -> dict[str, Any]:
    """Load an episode JSON file by ID."""
    ep_path = get_episode_path(episode_id, episodes_dir=episodes_dir)
    if not ep_path.exists():
        raise FileNotFoundError(f"Episode not found: {episode_id}")
    data = json.loads(ep_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Invalid episode JSON in {ep_path}")
    return data


def validate_episode(episode_data: dict[str, Any]) -> dict[str, Any]:
    """Validate an episode payload against the v3.0 Lean schema contract using stdlib only."""
    if not isinstance(episode_data, dict):
        raise ValueError("Episode payload must be a JSON object")

    keys = set(episode_data.keys())
    missing = sorted(_REQUIRED_ROOT_KEYS - keys)
    if missing:
        raise ValueError(f"Episode missing required keys: {', '.join(missing)}")
    unknown = sorted(keys - _ALLOWED_ROOT_KEYS)
    if unknown:
        raise ValueError(f"Episode contains unknown keys: {', '.join(unknown)}")

    if episode_data.get("schema_version") != "3.0":
        raise ValueError(f"Invalid schema_version {episode_data.get('schema_version')!r} (expected '3.0')")

    validate_episode_id(str(episode_data.get("episode_id") or ""))

    for req_str in ("title", "style_preset", "created_at", "updated_at"):
        val = episode_data.get(req_str)
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"Episode {req_str!r} must be a non-empty string")

    aspect = episode_data.get("aspect_ratio")
    if aspect not in VALID_ASPECT_RATIOS:
        raise ValueError(f"Invalid aspect_ratio {aspect!r} (expected one of {VALID_ASPECT_RATIOS})")

    for opt_str in ("topic", "genre", "custom_genre_prompt", "environment"):
        if opt_str in episode_data and not isinstance(episode_data[opt_str], str):
            raise ValueError(f"Episode {opt_str!r} must be a string")

    if "ai_model" in episode_data:
        ai_model = episode_data["ai_model"]
        if ai_model is not None and not isinstance(ai_model, str):
            raise ValueError("Episode 'ai_model' must be a string or null")

    if "story_length" in episode_data:
        slen = episode_data["story_length"]
        if slen not in _VALID_STORY_LENGTHS:
            raise ValueError(f"Invalid story_length {slen!r} (expected one of {sorted(_VALID_STORY_LENGTHS)})")

    if "target_duration_sec" in episode_data:
        tdur = episode_data["target_duration_sec"]
        if isinstance(tdur, bool) or not isinstance(tdur, int) or not (15 <= tdur <= 180):
            raise ValueError(f"Invalid target_duration_sec {tdur!r} (expected int 15..180)")

    if "characters" in episode_data:
        chars = episode_data["characters"]
        if not isinstance(chars, list):
            raise ValueError("Episode 'characters' must be a list")
        for idx, char in enumerate(chars):
            if not isinstance(char, dict):
                raise ValueError(f"Character[{idx}] must be an object")
            unknown_c = sorted(set(char.keys()) - _ALLOWED_CHAR_KEYS)
            if unknown_c:
                raise ValueError(f"Character[{idx}] unknown keys: {', '.join(unknown_c)}")
            for req_c in ("id", "name", "appearance"):
                val_c = char.get(req_c)
                if not isinstance(val_c, str) or not val_c.strip():
                    raise ValueError(f"Character[{idx}] {req_c!r} must be a non-empty string")
            if "role" in char and not isinstance(char["role"], str):
                raise ValueError(f"Character[{idx}] 'role' must be a string")
            if "preset_id" in char and char["preset_id"] is not None and not isinstance(char["preset_id"], str):
                raise ValueError(f"Character[{idx}] 'preset_id' must be a string or null")

    ref = episode_data.get("reference_sheet")
    if not isinstance(ref, dict):
        raise ValueError("Episode 'reference_sheet' must be an object")
    unknown_r = sorted(set(ref.keys()) - _ALLOWED_REF_KEYS)
    if unknown_r:
        raise ValueError(f"reference_sheet unknown keys: {', '.join(unknown_r)}")
    if "prompt" not in ref or not isinstance(ref["prompt"], str):
        raise ValueError("reference_sheet 'prompt' must be a string")
    if ref.get("status") not in VALID_STATUSES:
        raise ValueError(f"reference_sheet invalid status {ref.get('status')!r}")
    for opt_r in ("negative_prompt", "updated_at"):
        if opt_r in ref and not isinstance(ref[opt_r], str):
            raise ValueError(f"reference_sheet {opt_r!r} must be a string")

    scenes = episode_data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Episode 'scenes' must be a non-empty list")
    for idx, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ValueError(f"Scene[{idx}] must be an object")
        unknown_s = sorted(set(scene.keys()) - _ALLOWED_SCENE_KEYS)
        if unknown_s:
            raise ValueError(f"Scene[{idx}] unknown keys: {', '.join(unknown_s)}")
        sid = scene.get("id")
        if not isinstance(sid, str) or not SCENE_ID_RE.match(sid):
            raise ValueError(f"Scene[{idx}] invalid id {sid!r} (expected ^S[0-9]{{2,}}$)")
        stitle = scene.get("title")
        if not isinstance(stitle, str) or not stitle.strip():
            raise ValueError(f"Scene[{idx}] 'title' must be a non-empty string")
        for req_s in ("narration", "visual_prompt"):
            if req_s not in scene or not isinstance(scene[req_s], str):
                raise ValueError(f"Scene[{idx}] {req_s!r} must be a string")
        if scene.get("status") not in VALID_STATUSES:
            raise ValueError(f"Scene[{idx}] invalid status {scene.get('status')!r}")
        if "duration_sec" in scene:
            sdur = scene["duration_sec"]
            if isinstance(sdur, bool) or not isinstance(sdur, (int, float)) or not (1 <= float(sdur) <= 60):
                raise ValueError(f"Scene[{idx}] invalid duration_sec {sdur!r} (expected 1..60)")
        for opt_s in ("scene_type", "camera_notes", "negative_prompt", "updated_at"):
            if opt_s in scene and not isinstance(scene[opt_s], str):
                raise ValueError(f"Scene[{idx}] {opt_s!r} must be a string")

    return episode_data


def save_episode(episode_data: dict[str, Any], *, episodes_dir: Path | None = None) -> Path:
    """Validate and atomically persist an episode JSON payload."""
    ep_id = validate_episode_id(str(episode_data.get("episode_id") or ""))
    ep_path = get_episode_path(ep_id, episodes_dir=episodes_dir)
    payload = dict(episode_data)
    payload["updated_at"] = now_iso()
    validate_episode(payload)
    atomic_write_json(ep_path, payload)
    return ep_path


def list_episodes(*, episodes_dir: Path | None = None) -> list[dict[str, Any]]:
    """List saved v3 episodes sorted by episode_id."""
    root = _episodes_root(episodes_dir)
    if not root.exists():
        return []
    summaries: list[dict[str, Any]] = []
    for child in sorted(root.iterdir()):
        if not child.is_dir() or not EPISODE_ID_RE.match(child.name):
            continue
        ep_file = child / "episode.json"
        if not ep_file.exists():
            continue
        data = json.loads(ep_file.read_text(encoding="utf-8"))
        scenes = data.get("scenes") or []
        done_count = sum(1 for s in scenes if s.get("status") == "done")
        summaries.append(
            {
                "episode_id": str(data.get("episode_id") or child.name),
                "title": str(data.get("title") or child.name),
                "style_preset": str(data.get("style_preset") or DEFAULT_STYLE_PRESET),
                "aspect_ratio": str(data.get("aspect_ratio") or "16:9"),
                "scene_count": len(scenes),
                "done_count": done_count,
                "reference_status": str((data.get("reference_sheet") or {}).get("status") or "pending"),
                "updated_at": str(data.get("updated_at") or ""),
                "path": str(ep_file),
            }
        )
    return summaries


def mark_status(
    episode_id: str,
    target_id: str,
    status: str,
    *,
    episodes_dir: Path | None = None,
) -> dict[str, Any]:
    """Update status ('pending', 'copied', 'done') of S00/reference_sheet or a scene S01..SNN."""
    clean_status = str(status or "").strip().lower()
    if clean_status not in VALID_STATUSES:
        raise ValueError(f"Invalid status {status!r} (expected one of {VALID_STATUSES})")

    episode = load_episode(episode_id, episodes_dir=episodes_dir)
    clean_target = str(target_id or "").strip().upper()
    ts = now_iso()

    if clean_target in {"S00", "REF", "REFERENCE", "REFERENCE_SHEET"}:
        ref = dict(episode.get("reference_sheet") or {})
        ref["status"] = clean_status
        ref["updated_at"] = ts
        episode["reference_sheet"] = ref
    else:
        matched = False
        for scene in episode.get("scenes") or []:
            if str(scene.get("id") or "").strip().upper() == clean_target:
                scene["status"] = clean_status
                scene["updated_at"] = ts
                matched = True
                break
        if not matched:
            raise ValueError(f"Target {target_id!r} not found in episode {episode_id!r}")

    save_episode(episode, episodes_dir=episodes_dir)
    return episode


def _strip_json_fences(raw_text: str) -> str:
    text = raw_text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def draft_story_ai(
    episode_id: str,
    *,
    topic_note: str = "",
    genre: str | None = None,
    custom_genre_prompt: str | None = None,
    target_duration_sec: int | None = None,
    story_length: str | None = None,
    num_scenes: int | None = None,
    env_file: Path | None = None,
    episodes_dir: Path | None = None,
    presets_dir: Path | None = None,
    client: Any = None,
) -> dict[str, Any]:
    """Use Gemini (lazy-imported) to draft cohesive story, characters, and visual prompts."""
    episode = load_episode(episode_id, episodes_dir=episodes_dir)
    preset = load_preset(
        str(episode.get("style_preset") or DEFAULT_STYLE_PRESET),
        presets_dir=presets_dir,
        expected_kind="style",
    )

    clean_genre = str(genre or episode.get("genre") or "edukasi").strip() or "edukasi"
    clean_custom = str(
        custom_genre_prompt if custom_genre_prompt is not None else episode.get("custom_genre_prompt") or ""
    ).strip()
    plan = compute_pacing_plan(
        target_duration_sec=int(target_duration_sec or episode.get("target_duration_sec") or 60),
        story_length=str(story_length or episode.get("story_length") or "sedang"),
        num_scenes=num_scenes,
    )

    genre_entry = STORY_GENRE_MAP.get(clean_genre)
    if clean_genre == "custom" and clean_custom:
        genre_desc = clean_custom
    elif genre_entry:
        genre_desc = genre_entry["description"]
        if clean_custom:
            genre_desc = f"{genre_desc}; arahan khusus: {clean_custom}"
    else:
        genre_desc = "jelas, menarik, dan kohesif"

    title_ctx = str(episode.get("title") or episode_id)
    topic_ctx = str(episode.get("topic") or title_ctx)
    existing_chars = episode.get("characters") or []
    chars_ctx = ", ".join(f"{c.get('name')} ({c.get('appearance')})" for c in existing_chars)

    prompt = (
        "Kamu adalah sutradara cerita dan prompt engineer video AI.\n"
        f"Susun cerita video kohesif sebanyak TEPAT {plan['num_scenes']} adegan.\n"
        f"Judul Awal: {title_ctx}\n"
        f"Topik: {topic_ctx}\n"
        f"Genre / Gaya Bahasa: {genre_desc}\n"
        f"Style Visual: {preset['name']} ({preset['prompt_modifier']})\n"
        f"Aspect Ratio: {episode.get('aspect_ratio', '16:9')}\n"
        f"Target Durasi: {plan['target_duration_sec']} detik (~{plan['sec_per_scene']} detik/adegan, ~{plan['words_per_scene']} kata narasi/adegan).\n"
        + (f"Karakter Awal: {chars_ctx}\n" if chars_ctx else "")
        + (f"Catatan Tambahan Kreator: {topic_note.strip()}\n" if topic_note.strip() else "")
        + "\nKembalikan JSON ketat dengan struktur:\n"
        "{\n"
        '  "title": "Judul Episode Menarik",\n'
        '  "environment": "Deskripsi latar visual konsisten dalam bahasa Inggris",\n'
        '  "characters": [{"id": "char-1", "name": "Nama", "role": "Peran", "appearance": "Deskripsi visual konsisten dalam bahasa Inggris"}],\n'
        '  "scenes": [\n'
        '    {\n'
        '      "id": "S01",\n'
        '      "scene_type": "hook|spotlight|diagram|compare|timeline|takeaway",\n'
        '      "title": "Judul Singkat Adegan",\n'
        f'      "duration_sec": {plan["sec_per_scene"]},\n'
        '      "narration": "Narasi bahasa Indonesia natural untuk voiceover",\n'
        '      "visual_prompt": "Detailed English visual action prompt referencing consistent characters and environment",\n'
        '      "camera_notes": "Shot type, camera movement, lens/framing notes in English",\n'
        '      "negative_prompt": "Elements to avoid in English"\n'
        '    }\n'
        "  ]\n"
        "}\n"
        "Pastikan S01 bertipe 'hook' dan adegan terakhir bertipe 'takeaway'. Jangan gunakan merek berhak cipta."
    )

    gen_types = None
    if client is None:
        api_key = EnvVault(env_file).get_secret("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY belum terpasang di studio/.env.")
        from google import genai
        from google.genai import types as gen_types

        client = genai.Client(api_key=api_key, http_options={"timeout": 75000})

    raw_json: dict[str, Any] | None = None
    used_model = DEFAULT_GEMINI_MODELS[0]
    last_exc: Exception | None = None

    for idx, cand_model in enumerate(DEFAULT_GEMINI_MODELS):
        try:
            kwargs: dict[str, Any] = {"model": cand_model, "contents": [prompt]}
            if gen_types is not None:
                kwargs["config"] = gen_types.GenerateContentConfig(
                    response_mime_type="application/json",
                    max_output_tokens=8192,
                )
            resp = client.models.generate_content(**kwargs)
            raw_text = _strip_json_fences(str(getattr(resp, "text", "") or ""))
            if not raw_text:
                raise ValueError("Empty response from Gemini")
            raw_json = json.loads(raw_text)
            used_model = cand_model
            break
        except Exception as exc:
            last_exc = exc
            msg = str(exc).lower()
            transient = any(tok in msg for tok in ("503", "429", "unavailable", "resource_exhausted", "high demand"))
            if not transient or idx == len(DEFAULT_GEMINI_MODELS) - 1:
                raise
            time.sleep(1.5)

    if not isinstance(raw_json, dict) or not isinstance(raw_json.get("scenes"), list) or not raw_json["scenes"]:
        raise RuntimeError("AI gagal menyusun daftar adegan yang valid.") from last_exc

    ts = now_iso()
    allowed_types = {"hook", "spotlight", "diagram", "compare", "timeline", "takeaway"}
    clean_chars: list[dict[str, Any]] = []
    for idx, char in enumerate(raw_json.get("characters") or [], 1):
        if not isinstance(char, dict):
            continue
        cname = str(char.get("name") or f"Character {idx}").strip()
        cappear = str(char.get("appearance") or cname).strip()
        clean_chars.append(
            {
                "id": str(char.get("id") or f"char-{idx}").strip() or f"char-{idx}",
                "name": cname,
                "role": str(char.get("role") or "Character").strip(),
                "appearance": cappear,
                "preset_id": char.get("preset_id"),
            }
        )
    if clean_chars:
        episode["characters"] = clean_chars

    clean_scenes: list[dict[str, Any]] = []
    for idx, scene in enumerate(raw_json["scenes"][:30], 1):
        if not isinstance(scene, dict):
            continue
        stype = str(scene.get("scene_type") or "spotlight").strip().lower()
        if stype not in allowed_types:
            stype = "spotlight"
        dur_val = scene.get("duration_sec") or plan["sec_per_scene"]
        try:
            dur_num = max(1.0, min(60.0, float(dur_val)))
        except (TypeError, ValueError):
            dur_num = float(plan["sec_per_scene"])

        clean_scenes.append(
            {
                "id": f"S{idx:02d}",
                "title": str(scene.get("title") or f"Adegan {idx}").strip(),
                "scene_type": stype,
                "duration_sec": dur_num,
                "narration": str(scene.get("narration") or f"Adegan {idx}.").strip(),
                "visual_prompt": str(scene.get("visual_prompt") or f"Scene {idx} visual action.").strip(),
                "camera_notes": str(scene.get("camera_notes") or "Medium shot, smooth steady camera.").strip(),
                "negative_prompt": str(
                    scene.get("negative_prompt") or preset.get("negative_prompt") or ""
                ).strip(),
                "status": "pending",
                "updated_at": ts,
            }
        )

    if not clean_scenes:
        raise RuntimeError("AI tidak menghasilkan adegan yang dapat dipakai.")

    episode["title"] = str(raw_json.get("title") or episode["title"]).strip() or episode["title"]
    episode["environment"] = str(raw_json.get("environment") or episode.get("environment") or "").strip()
    episode["genre"] = clean_genre
    episode["custom_genre_prompt"] = clean_custom
    episode["story_length"] = plan["story_length"]
    episode["target_duration_sec"] = plan["target_duration_sec"]
    episode["scenes"] = clean_scenes
    episode["ai_model"] = used_model

    from studio_os.prompt_pack import build_reference_prompt

    episode["reference_sheet"] = {
        "prompt": build_reference_prompt(episode, preset),
        "negative_prompt": str(preset.get("negative_prompt") or ""),
        "status": "pending",
        "updated_at": ts,
    }
    save_episode(episode, episodes_dir=episodes_dir)
    return {
        "episode_id": episode_id,
        "model": used_model,
        "pacing": plan,
        "episode": episode,
    }
