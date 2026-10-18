import unreal

for path in ["/Game/Input/IMC_Default", "/Game/Input/IMC_MouseLook"]:
    asset = unreal.load_asset(path)
    unreal.log("INPUT_CONTEXT {}".format(path))
    for mapping in asset.get_editor_property("mappings"):
        action = mapping.get_editor_property("action")
        key = mapping.get_editor_property("key")
        triggers = mapping.get_editor_property("triggers")
        modifiers = mapping.get_editor_property("modifiers")
        unreal.log("INPUT_MAPPING action={} key={} triggers={} modifiers={}".format(action.get_name() if action else "None", key.get_display_name(), triggers, modifiers))
