import unreal

bp = unreal.load_asset('/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown')
if not bp:
    raise RuntimeError('BP_PlayerCharacter_TopDown is missing')
for graph in bp.get_editor_property('ubergraph_pages'):
    unreal.log('BP_GRAPH {}'.format(graph.get_name()))
    for node in graph.nodes:
        unreal.log('BP_NODE {} | {} | {}'.format(node.get_name(), node.get_class().get_name(), node.get_node_title(unreal.NodeTitleType.FULL_TITLE)))
        for pin in node.pins:
            links = ['{}.{}'.format(p.get_owning_node().get_name(), p.get_name()) for p in pin.linked_to]
            if links:
                unreal.log('BP_PIN {}.{} {} -> {}'.format(node.get_name(), pin.get_name(), pin.direction, links))
