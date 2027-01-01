REPLY_FORMAT_PLACEHOLDER = "{{reply_format}}"
WRITING_TARGET_SHARE_OF_LIMIT = 0.6


def writing_targets(configuration: dict) -> dict:
    formats = configuration["formats"]
    labeled_reply = formats["labeled_reply"]
    label_limits = [
        written_label["maximum_words"]
        for label in labeled_reply["labels"]
        for written_label in (label, label.get("alternative"))
        if written_label and "maximum_words" in written_label
    ]
    limits = {
        "confirmation_words": formats["confirmation"]["maximum_words"],
        "body_words": labeled_reply["body"]["maximum_words"],
        "label_words": max(label_limits),
        "list_item_words": configuration["lists"]["item"]["maximum_words"],
    }
    return {
        name: max(1, round(limit * WRITING_TARGET_SHARE_OF_LIMIT))
        for name, limit in limits.items()
    }


def asset_menu(assets: dict) -> str:
    return "\n".join(
        f"- {name}: {asset['fits']}" + (f"; {asset['how']}" if "how" in asset else "")
        for name, asset in assets.items()
    )


def expand_reply_format_instructions(
    text: str, configuration: dict | None = None
) -> str:
    if REPLY_FORMAT_PLACEHOLDER not in text:
        return text
    if configuration is None:
        from reply_format_configuration import REPLY_FORMAT_DOCUMENT

        configuration = REPLY_FORMAT_DOCUMENT
    labels = configuration["formats"]["labeled_reply"]["labels"]
    emphasis = configuration["syntax"]["label_emphasis_marker"]
    values = {
        **configuration,
        "writing_targets": writing_targets(configuration),
        "asset_menu": asset_menu(configuration["assets"]),
        "label_instructions": "\n\n".join(
            f"`{emphasis}{written_label['name'][0].upper() + written_label['name'][1:]}:{emphasis}` {written_label['instruction']}"
            for label in labels
            for written_label in filter(None, (label, label.get("alternative")))
        ),
    }
    instructions = "\n\n".join(
        paragraph.format_map(values)
        for paragraph in configuration["instruction_paragraphs"]
    )
    return text.replace(REPLY_FORMAT_PLACEHOLDER, instructions)
