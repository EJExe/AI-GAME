import unreal

bp = unreal.load_asset("/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown")
for graph in bp.get_editor_property("ubergraph_pages"):
    unreal.log("GRAPH {}".format(graph.get_name()))
    for node in graph.nodes:
        unreal.log("NODE {} {}".format(node.get_class().get_name(), node.get_node_title(unreal.NodeTitleType.LIST_VIEW)))
