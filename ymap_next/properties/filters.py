from collections.abc import Iterator

import bpy
from bpy.props import (
    EnumProperty,
    PointerProperty,
    StringProperty,
)
from bpy.types import (
    Context,
    PropertyGroup,
    Scene,
)

from ..context import active_group
from .map import MapLodLevelEnumItems


class MapEntityFilterProperties(PropertyGroup):
    """Filter state for the map entities UI list. Read by ``MapEntity.is_filtered``."""

    filter_type: EnumProperty(
        name="Filter By",
        items=(
            ("all", "All", "Tüm varlıkları göster"),
            ("lod_level", "LOD Level", "Yalnızca seçili LOD seviyesindeki varlıkları göster"),
            ("kind", "Kind", "Yalnızca seçili türdeki varlıkları göster"),
            ("container", "Container", "Yalnızca seçili konteynere atanmış varlıkları göster"),
        ),
    )
    lod_level: EnumProperty(items=MapLodLevelEnumItems, name="LOD Level")
    kind: EnumProperty(
        name="Kind",
        items=(
            ("regular", "Regular", "Normal (MLO dışı) varlıklar"),
            ("mlo", "MLO", "MLO örnek varlıkları"),
            ("orphan_hd", "Orphan HD", "Yetim HD varlıklar (LOD üst nesnesi olmayan HD)"),
        ),
    )

    def _search_containers(self, context: Context, _edit_text: str) -> Iterator[str]:
        group = active_group(context)
        if group:
            for m in sorted(group.maps, key=lambda m: m.ui_tree_sort_id):
                yield m.ui_label

    def _on_container_update(self, context: Context):
        name = self.container_name
        name_stripped = self.container_name.strip()
        if name != name_stripped:
            self.container_name = name_stripped

    container_name: StringProperty(
        name="Container",
        search=_search_containers,
        update=_on_container_update,
    )


def get_map_entity_filter(context) -> MapEntityFilterProperties:
    return context.scene.sz_map_entity_filter


def register():
    Scene.sz_map_entity_filter = PointerProperty(type=MapEntityFilterProperties)


def unregister():
    del Scene.sz_map_entity_filter
