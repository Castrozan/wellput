import re
from string import Formatter

from reply_restriction_contracts import REPLY_RESTRICTIONS

WRITING_TARGET_NAMES = (
    "confirmation_words",
    "body_words",
    "label_words",
    "list_item_words",
)


def require_fields(value, fields, location):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError(f"{location} must contain exactly {', '.join(sorted(fields))}")


def require_nonnegative_integer(value, location):
    if type(value) is not int or value < 0:
        raise ValueError(f"{location} must be a nonnegative integer")


def require_nonempty_text(value, location):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{location} must be a nonempty string")


def require_text_mapping(value, location):
    if not isinstance(value, dict) or not value:
        raise ValueError(f"{location} must be a nonempty mapping")
    for key, item in value.items():
        require_nonempty_text(key, location)
        require_nonempty_text(item, location)


def validate_word_budget(budget, location):
    require_fields(budget, ("maximum_words", "grace_words"), location)
    for field, value in budget.items():
        require_nonnegative_integer(value, f"{location}.{field}")


def validate_reply_labels(configured_labels):
    if not isinstance(configured_labels, list) or not configured_labels:
        raise ValueError("labeled replies require at least one label")
    labels = {}
    for label in configured_labels:
        _validate_reply_label(label, labels)
    return labels


def _validate_reply_label(label: dict, labels: dict) -> None:
    required_fields = {"name", "maximum_words", "grace_words", "instruction"}
    if isinstance(label, dict) and "alternative" in label:
        required_fields.add("alternative")
        require_fields(
            label["alternative"], ("name", "instruction"), "label alternative"
        )
    require_fields(label, required_fields, "label")
    name = label["name"]
    configured_names = {
        existing.casefold() for existing in label_names_by_written_name(labels)
    }
    for written_label in filter(None, (label, label.get("alternative"))):
        written_name = written_label["name"]
        require_nonempty_text(written_name, "label name")
        if written_name.casefold() in configured_names:
            raise ValueError("reply labels must have distinct nonempty names")
        configured_names.add(written_name.casefold())
        require_nonempty_text(
            written_label["instruction"], f"{written_name}.instruction"
        )
    for field in ("maximum_words", "grace_words"):
        require_nonnegative_integer(label[field], f"{name}.{field}")
    labels[name] = label


def label_names_by_written_name(labels: dict) -> dict:
    names = {name: name for name in labels}
    for name, label in labels.items():
        if "alternative" in label:
            names[label["alternative"]["name"]] = name
    return names


def compile_reply_pattern(value, location):
    require_nonempty_text(value, location)
    try:
        return re.compile(value, re.IGNORECASE)
    except re.error as error:
        raise ValueError(f"{location}: {error}") from error


def validate_message_template(message, placeholders, location):
    require_nonempty_text(message, location)
    for _, field, specification, conversion in Formatter().parse(message):
        if not _template_field_is_supported(
            field, specification, conversion, placeholders
        ):
            raise ValueError(f"{location} has an unsupported placeholder: {field}")


def _template_field_is_supported(
    field, specification, conversion, placeholders
) -> bool:
    return field is None or (
        field in placeholders and not specification and not conversion
    )


def validate_artifact_patterns(restriction, patterns):
    expected_groups = {
        "pattern": {"generic_kind", "numbered_kind", "number"},
        "required_pattern": {"kind", "number"},
    }
    for field, groups in expected_groups.items():
        if groups.difference(patterns[field].groupindex):
            raise ValueError(
                f"unlinked_artifact.{field} requires groups {sorted(groups)}"
            )
    require_text_mapping(restriction["kind_paths"], "artifact kinds")


def validate_restriction(restriction):
    if not isinstance(restriction, dict):
        raise ValueError("reply restrictions must be objects")
    name, parameters, placeholders = _restriction_contract(restriction)
    require_fields(restriction, {"name", "message"} | parameters, name)
    validate_message_template(restriction["message"], placeholders, f"{name}.message")
    patterns = {
        field: compile_reply_pattern(restriction[field], f"{name}.{field}")
        for field in parameters
        if field.endswith("pattern")
    }
    _validate_restriction_specific_fields(name, restriction, patterns)
    return patterns


def _restriction_contract(restriction):
    name = restriction.get("name")
    if not isinstance(name, str) or name not in REPLY_RESTRICTIONS:
        raise ValueError(f"unknown reply restriction: {name}")
    definition = REPLY_RESTRICTIONS[name]
    return name, definition.parameters, definition.placeholders


def _validate_restriction_specific_fields(name, restriction, patterns) -> None:
    if name == "unlinked_artifact":
        validate_artifact_patterns(restriction, patterns)
    if name == "sentence_dash":
        require_text_mapping(restriction["characters"], "sentence dash characters")
        if any(len(character) != 1 for character in restriction["characters"]):
            raise ValueError("sentence dash keys must be single characters")


def validate_assets(assets):
    if not isinstance(assets, dict):
        raise ValueError("assets must be an object of assets by name")
    for name, asset in assets.items():
        require_nonempty_text(name, "asset name")
        optional_fields = (
            {"how"} if isinstance(asset, dict) and "how" in asset else set()
        )
        require_fields(asset, {"fits"} | optional_fields, f"assets.{name}")
        for field, value in asset.items():
            require_nonempty_text(value, f"assets.{name}.{field}")


def validate_instruction_templates(document):
    paragraphs = document["instruction_paragraphs"]
    if not isinstance(paragraphs, list) or not paragraphs:
        raise ValueError("instruction paragraphs must be a nonempty list")
    values = {
        **document,
        "label_instructions": "",
        "asset_menu": "",
        "writing_targets": dict.fromkeys(WRITING_TARGET_NAMES, 0),
    }
    for paragraph in paragraphs:
        require_nonempty_text(paragraph, "instruction paragraph")
        try:
            paragraph.format_map(values)
        except (KeyError, ValueError, TypeError, AttributeError, IndexError) as error:
            raise ValueError(f"invalid instruction paragraph: {error}") from error
