"""The rules for who wins a clash, and how each folder's objects are named."""

from collections import Counter, defaultdict

import pytest

from stellaris_patcher.core.definitions import read_definitions
from stellaris_patcher.core.merge_rules import SCRIPT_FOLDERS, load_rules
from stellaris_patcher.paradox.game import DEFAULT_STEAM_DIRS, GameNotFound, find_game
from stellaris_patcher.paradox.script import scan, value_of


def _keys(path: str, text: str) -> list[str]:
    data = text.encode()
    return [d.key for d in read_definitions(path, data, load_rules().for_file(path), "l_english")]


@pytest.mark.parametrize(
    ("folder", "block", "field"),
    [
        ("ambient_objects", "ambient_object", "name"),
        ("component_sets", "component_set", "key"),
        ("component_templates", "utility_component_template", "key"),
        ("global_ship_designs", "ship_design", "name"),
        ("message_types", "message_type", "key"),
        ("scripted_loc", "defined_text", "name"),
        ("section_templates", "ship_section_template", "key"),
        ("ship_behaviors", "ship_behavior", "name"),
    ],
)
def test_objects_that_share_a_block_name_are_told_apart(
    folder: str, block: str, field: str
) -> None:
    text = f'{block} = {{ {field} = "ONE" }}\n{block} = {{ {field} = TWO }}\n'
    assert _keys(f"common/{folder}/x.txt", text) == ["ONE", "TWO"]


def test_an_object_named_by_an_inline_script_is_skipped() -> None:
    text = "weapon_component_template = { inline_script = { script = a/b TIER = 1 } }"
    assert _keys("common/component_templates/x.txt", text) == []


def test_the_naming_field_may_be_in_capitals() -> None:
    text = 'special_project = { KEY = "ONE" }\nspecial_project = { key = "TWO" }'
    assert _keys("common/special_projects/x.txt", text) == ["ONE", "TWO"]


def test_every_field_rule_says_which_field() -> None:
    rules = load_rules().by_folder.values()
    assert [r.folder for r in rules if (r.unit == "field") != bool(r.field)] == []


@pytest.mark.check_install
def test_the_rules_tell_the_real_games_objects_apart() -> None:
    """If this fails, a folder's row in merge_rules.json names its objects wrongly."""
    try:
        root = find_game(DEFAULT_STEAM_DIRS).install_dir
    except GameNotFound:
        pytest.skip("Stellaris isn't installed here.")
    rules = load_rules()
    names: dict[str, Counter[str]] = defaultdict(Counter)
    blocks: Counter[str] = Counter()
    unnamed: Counter[str] = Counter()
    for top in SCRIPT_FOLDERS:
        for file in (root / top).rglob("*.txt"):
            path = file.relative_to(root).as_posix()
            folder = path.rpartition("/")[0]
            rule = rules.for_file(path)
            if rule.unit not in ("key", "field"):
                continue
            data = file.read_bytes()
            names[folder].update(d.key for d in read_definitions(path, data, rule, "l_english"))
            if rule.unit == "field":
                field = rule.field.encode()
                found = [e for e in scan(data) if e.block]
                blocks[folder] += len(found)
                unnamed[folder] += sum(
                    not (value_of(data, e, field) or value_of(data, e, field.upper()))
                    and b"inline_script" not in data[e.start : e.end]
                    for e in found
                )
    shared = [
        f"{folder}: {count} of {keys.total()} objects are called {name}"
        for folder, keys in names.items()
        for name, count in keys.most_common(1)
        if count >= 5 and count > keys.total() / 2
    ]
    # Catches a rule with the wrong field: most message types have a `name` too, but
    # it's their title. One in 100 is allowed, for a slip in the game's own files.
    missing = [
        f"{folder}: {count} blocks have neither the naming field nor an inline script"
        for folder, count in unnamed.items()
        if count > blocks[folder] / 100
    ]
    assert shared + missing == []
