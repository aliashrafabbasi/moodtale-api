from pathlib import Path
import re
import yaml

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"
MODULES_DIR = PROMPTS_DIR / "modules"
MOODS_DIR = PROMPTS_DIR / "moods"
RUNTIME_DIR = PROMPTS_DIR / "runtime"

# Groq on_demand tier caps request size (~6000 tokens). Runtime prompt stays under that.
MAX_HISTORY_CHARS = 4000

MOOD_ALIASES = {
    "sad": "sad",
    "depressed": "sad",
    "melancholy": "sad",
    "grief": "sad",
    "heartbroken": "sad",
    "happy": "happy",
    "joyful": "happy",
    "excited": "happy",
    "euphoric": "happy",
    "cheerful": "happy",
    "angry": "angry",
    "furious": "angry",
    "rage": "angry",
    "bitter": "angry",
    "frustrated": "angry",
    "romantic": "romantic",
    "love": "romantic",
    "longing": "romantic",
    "passionate": "romantic",
    "flirty": "flirty",
    "flirt": "flirty",
    "playful": "flirty",
    "teasing": "flirty",
    "seductive": "flirty",
    "anxious": "anxious",
    "anxiety": "anxious",
    "nervous": "anxious",
    "worried": "anxious",
    "fear": "anxious",
    "fearful": "anxious",
    "motivated": "motivated",
    "ambitious": "motivated",
    "determined": "motivated",
    "inspired": "motivated",
    "driven": "motivated",
    "calm": "calm",
    "peaceful": "calm",
    "serene": "calm",
    "relaxed": "calm",
    "nostalgic": "nostalgic",
    "wistful": "nostalgic",
    "memories": "nostalgic",
    "mysterious": "mysterious",
    "curious": "mysterious",
    "intriguing": "mysterious",
    "adventurous": "adventurous",
    "rebellious": "adventurous",
    "wild": "adventurous",
    "lonely": "lonely",
    "isolated": "lonely",
    "alone": "lonely",
    "hopeful": "hopeful",
    "optimistic": "hopeful",
    "confused": "confused",
    "lost": "confused",
    "uncertain": "confused",
    "jealous": "jealous",
    "envious": "jealous",
    "grateful": "grateful",
    "thankful": "grateful",
    "content": "grateful",
    "bored": "bored",
    "restless": "bored",
    "dreamy": "dreamy",
    "whimsical": "dreamy",
    "fantasy": "dreamy",
    "dark": "dark",
    "brooding": "dark",
    "gothic": "dark",
    "humorous": "humorous",
    "funny": "humorous",
    "comedy": "humorous",
    "sarcastic": "humorous",
}

MODULE_ORDER = [
    "01_identity",
    "02_narrative_craft",
    "03_story_structure",
    "04_language_and_voice",
    "05_sensory_palette",
    "06_character_and_dialogue",
    "07_continuation_rules",
    "08_quality_and_anti_patterns",
    "09_opening_hooks",
    "10_resolution_patterns",
    "11_emotional_vocabulary",
    "12_interactive_scenarios",
    "13_craft_examples",
]

_cache: dict[str, str] = {}
_runtime_profiles: dict | None = None


def _read_yaml(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _read_module(name: str) -> str:
    if name in _cache:
        return _cache[name]

    path = MODULES_DIR / f"{name}.yaml"
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    content = (data or {}).get("content", "").strip()
    _cache[name] = content
    return content


def normalize_mood(mood: str) -> str:
    key = mood.lower().strip().replace("-", " ").replace("_", " ")
    return MOOD_ALIASES.get(key, key)


def get_mood_profile(mood: str) -> str:
    canonical = normalize_mood(mood)
    path = MOODS_DIR / f"{canonical}.yaml"

    if not path.exists():
        path = MOODS_DIR / "_default.yaml"

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    profile = (data or {}).get("profile", "").strip()
    return profile.replace("{MOOD}", mood.strip())


def _get_runtime_profiles() -> dict:
    global _runtime_profiles
    if _runtime_profiles is None:
        data = _read_yaml(RUNTIME_DIR / "mood_profiles.yaml")
        _runtime_profiles = data.get("profiles", {})
    return _runtime_profiles


def get_runtime_mood_profile(mood: str) -> str:
    canonical = normalize_mood(mood)
    profiles = _get_runtime_profiles()
    profile = profiles.get(canonical) or profiles.get("_default", {})

    if not profile:
        return f"ACTIVE MOOD: {mood.strip()}\nEmbody this mood through action, detail, and rhythm."

    lines = [
        f"ACTIVE MOOD: {mood.strip()} ({canonical})",
        f"Essence: {profile.get('essence', '')}",
        f"Palette: {profile.get('palette', '')}",
        f"Landing: {profile.get('landing', '')}",
        f"Avoid: {profile.get('avoid', '')}",
        f"Mood emojis (USE HEAVILY — min 15 per segment, ONLY from this list): {profile.get('emojis', '✨ 🎭 💫')}",
    ]
    return "\n".join(lines)


_EMOJI_EXAMPLE = (
    "EMOJI DENSITY EXAMPLE (match or exceed this):\n"
    "😊✨🌞🎉💛\n\n"
    "Ali stepped into golden light 😊 The air tasted like summer ✨ "
    '"Finally," he breathed, grinning 🌞\n\n'
    "Laughter spilled from the kitchen 🎉 Warm bread smell wrapped around him 💛 "
    "Everything felt possible ✨\n\n"
    "🌈✨😊💛🎉\n"
)


_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF"
    "\U0001F600-\U0001F64F\U0001F680-\U0001F6FF\U00002700-\U000027BF"
    "\U0000FE0F\U0000200D]"
)


def _emoji_count(text: str) -> int:
    return len(_EMOJI_RE.findall(text))


def get_mood_emoji_pool(mood: str) -> list[str]:
    canonical = normalize_mood(mood)
    profiles = _get_runtime_profiles()
    profile = profiles.get(canonical) or profiles.get("_default", {})
    raw = str(profile.get("emojis", "✨ 🎭 💫 🌈"))
    pool = [e for e in raw.split() if e.strip() and not e.startswith("—")]
    return pool or ["✨", "🎭", "💫", "🌈", "⭐", "💫"]


def _is_emoji_only_line(line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    return _EMOJI_RE.sub("", s).strip() == ""


def enrich_story_emojis(story: str, mood: str, min_total: int = 18) -> str:
    """Ensure heavy mood emoji use even when the model under-delivers."""
    pool = get_mood_emoji_pool(mood)
    text = story.strip()
    if not text:
        return text

    lines = text.split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    while lines and _is_emoji_only_line(lines[0]):
        lines.pop(0)
    while lines and _is_emoji_only_line(lines[-1]):
        lines.pop()

    body = "\n".join(lines).strip()
    header = " ".join(pool[: min(6, len(pool))])
    footer = " ".join(pool[: min(5, len(pool))])

    chunks = re.split(r'(?<=[.!?…"\'"])\s+|\n+', body)
    out: list[str] = []
    pi = 0
    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue
        e1 = pool[pi % len(pool)]
        e2 = pool[(pi + 1) % len(pool)]
        pi += 2
        if _emoji_count(chunk) >= 2:
            out.append(chunk)
        elif _emoji_count(chunk) == 1:
            out.append(f"{chunk} {e1}")
        else:
            out.append(f"{chunk} {e1} {e2}")

    body = " ".join(out) if out else body
    combined = f"{header}\n\n{body}\n\n{footer}"

    while _emoji_count(combined) < min_total:
        combined = combined.replace(f"\n\n{body}\n\n", f"\n\n{body} {pool[pi % len(pool)]}\n\n", 1)
        pi += 1
        if pi > min_total + 10:
            break

    return combined


def _read_runtime_core() -> str:
    cache_key = "runtime_core"
    if cache_key in _cache:
        return _cache[cache_key]

    data = _read_yaml(RUNTIME_DIR / "core.yaml")
    content = data.get("content", "").strip()
    _cache[cache_key] = content
    return content


def build_full_system_prompt(mood: str | None = None, include_continuation: bool = True) -> str:
    parts = []

    for module in MODULE_ORDER:
        if module == "07_continuation_rules" and not include_continuation:
            continue
        content = _read_module(module)
        if content:
            parts.append(content)

    if mood:
        parts.append(get_mood_profile(mood))

    return "\n\n".join(parts)


def build_system_prompt(
    mood: str | None = None,
    include_continuation: bool = True,
    variant: str = "runtime",
    username: str = "",
) -> str:
    if variant == "full":
        return build_full_system_prompt(mood, include_continuation)

    parts = [_read_runtime_core()]
    if mood:
        parts.append(get_runtime_mood_profile(mood))
    identity = _reader_identity_block(username)
    if identity:
        parts.append(identity)
    return "\n\n".join(parts)


def _reader_identity_block(username: str) -> str:
    name = username.strip()
    if not name:
        return ""
    return (
        f"READER IDENTITY (mandatory):\n"
        f"- The reader's real name is {name}.\n"
        f"- The protagonist of this story IS {name} unless conversation history already established otherwise.\n"
        f"- Never swap the protagonist for random names. Secondary characters may have other names.\n"
        f'- If the reader asks about their name ("what\'s my name", "who am I", "what am I called"), '
        f'reveal "{name}" clearly in the story — through dialogue or narration. Never leave it a mystery.'
    )


def _identity_question_hint(user_input: str, username: str) -> str:
    if not username.strip():
        return ""

    lower = user_input.lower()
    triggers = (
        "my name",
        "who am i",
        "what am i called",
        "what's my name",
        "whats my name",
        "what is my name",
        "tell me my name",
    )
    if not any(t in lower for t in triggers):
        return ""

    name = username.strip()
    return (
        f"\nSPECIAL INSTRUCTION: The user is asking for their name. "
        f'In your story, clearly reveal the protagonist\'s name as "{name}" '
        f"(a character says it, or narration states it). Do NOT use other names for the protagonist. "
        f"Do NOT treat this as an unsolved mystery.\n"
    )


def _mood_shift_block(previous_mood: str | None, new_mood: str) -> str:
    if not previous_mood or not previous_mood.strip():
        return ""
    prev = normalize_mood(previous_mood)
    curr = normalize_mood(new_mood)
    if prev == curr:
        return ""
    return (
        f"\nMOOD SHIFT (mandatory — reader changed mood):\n"
        f"- Previous mood: {previous_mood.strip()} ({prev})\n"
        f"- NEW mood: {new_mood.strip()} ({curr})\n"
        f"- Do NOT continue the old mood's scene, tone, or romantic/subplot fixation.\n"
        f"- Pivot: new atmosphere, imagery, and emotional register for the NEW mood.\n"
        f"- Same protagonist unless history says otherwise — but you MAY time-skip or change setting.\n"
        f"- If history was flirty/romantic and mood is now different, leave that thread unless the user message asks to continue it.\n"
        f"- Replace opening/closing emojis with the NEW mood's emoji set only.\n"
    )


def _reader_name_block(username: str) -> str:
    name = username.strip()
    if not name:
        return ""
    return (
        f"READER NAME: {name}\n"
        f"- Protagonist = {name}. Use this name in the story naturally.\n\n"
    )


def build_initial_user_message(
    mood: str, user_message: str = "", username: str = ""
) -> str:
    reader = _reader_name_block(username)
    seed = user_message.strip()
    identity_hint = _identity_question_hint(seed, username)
    if seed:
        return (
            f"{reader}"
            f"ACTIVE MOOD: {mood.strip()}\n\n"
            f"USER MESSAGE (build the entire story from this — this is your seed):\n"
            f'"{seed}"\n\n'
            f"{identity_hint}"
            "Instructions:\n"
            "- Read the user's message carefully. Capture its meaning, emotion, and imagery.\n"
            "- Generate a short cinematic story that grows directly FROM this message.\n"
            "- Their words define the scene, conflict, or feeling — transform into narrative prose.\n"
            "- Honor the active mood while staying true to what they wrote.\n"
            "- Let mood shape genre and atmosphere — do not force romance unless mood/user message calls for it.\n"
            "- Write in the user's language if non-English, always in Roman (Latin) script — Roman Urdu/Hindi OK, no native script.\n"
            "- MINIMUM 15 emojis from mood list — every paragraph at least 2 emojis.\n"
            f"{_EMOJI_EXAMPLE}"
            "- Output only story prose + emojis — no title, labels, or meta commentary."
        )

    return (
        f"{reader}"
        f"ACTIVE MOOD: {mood.strip()}\n\n"
        "Begin a new MoodTale story. Open with an irresistible hook. "
        "Honor the mood completely. "
        "Write in the user's language if non-English — always Roman letters (Roman Urdu/Hindi etc.), never Urdu/Arabic/Devanagari script. "
        "MINIMUM 15 emojis — first line 4-6 emojis, last line 3-5 emojis, 2+ per paragraph. "
        f"{_EMOJI_EXAMPLE}"
        "Output only the story prose + emojis — no title, "
        "no labels, no meta commentary."
    )


def trim_conversation_history(history: str, max_chars: int = MAX_HISTORY_CHARS) -> str:
    history = history.strip()
    if len(history) <= max_chars:
        return history

    trimmed = history[-max_chars:]
    cut = trimmed.find("\n")
    if cut != -1:
        trimmed = trimmed[cut + 1 :]
    return f"[...earlier story truncated...]\n{trimmed}"


def build_continuation_user_message(
    mood: str,
    conversation_history: str,
    user_input: str,
    username: str = "",
    previous_mood: str | None = None,
) -> str:
    history = trim_conversation_history(conversation_history)
    seed = user_input.strip()
    reader = _reader_name_block(username)
    identity_hint = _identity_question_hint(seed, username)
    mood_shift = _mood_shift_block(previous_mood, mood)
    return (
        f"{reader}"
        f"ACTIVE MOOD: {mood.strip()}\n"
        f"{mood_shift}\n"
        f"CONVERSATION HISTORY:\n{history}\n\n"
        f'USER MESSAGE (integrate this — their words drive the next story beat):\n"{seed}"\n\n'
        f"{identity_hint}"
        "Instructions:\n"
        "- Understand the context of their message within the story so far.\n"
        "- Use their sentence as direction: action, dialogue, plot turn, or emotional shift.\n"
        "- Keep established facts consistent, but ADD new movement — never repeat the same scene beat.\n"
        "- Honor ACTIVE MOOD (and MOOD SHIFT if present) over old atmosphere in history.\n"
        "- Write in the user's language, Roman script only (e.g. Roman Urdu: 'aaj barish', not native script).\n"
        "- If the message is short ('ok', 'yes', 'continue', 'more'), advance with a fresh beat — no recap.\n"
        "- MINIMUM 15 emojis — first line 4-6, last line 3-5, 2+ emojis in every paragraph.\n"
        f"{_EMOJI_EXAMPLE}"
        "- Output only the next story segment + emojis — no title, labels, or meta commentary."
    )


def list_available_moods() -> list[str]:
    return sorted(
        path.stem
        for path in MOODS_DIR.glob("*.yaml")
        if path.stem != "_default"
    )
