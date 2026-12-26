from bpy.props import EnumProperty
from bpy.types import Operator

from ...shared.game_assets.operators import EntityObjectsFromGameInstallationOperatorBase
from ...sollumz_preferences import get_addon_preferences
from ..context import active_group
from ..instancing import instance_map_entities, uninstance_map_entities
from ..map_index import MAP_INDEX
from ..properties.map import MapLodLevelEnumFlagItems


class SOLLUMZ_OT_map_instance_entities(Operator):
    bl_idname = "sollumz.map_instance_entities"
    bl_label = "Instance Entities"
    bl_description = (
        "Aktif harita grubundaki varlıklar için paylaşılan varlık kütüphanesinden bağlı düzenlenebilir Blender nesneleri oluştur. Zaten bağlı olanlar atlanır"
    )
    bl_options = {"REGISTER", "UNDO"}

    lod_levels: EnumProperty(
        name="LOD Levels",
        description="Yalnızca seçili LOD seviyelerindeki varlıkları örnekle",
        items=MapLodLevelEnumFlagItems,
        options={"ENUM_FLAG"},
        default={item[0] for item in MapLodLevelEnumFlagItems},  # all levels
    )

    @classmethod
    def poll(cls, context):
        group = active_group(context)
        return group is not None and group.entities

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout
        layout.label(text="LOD Levels")
        layout.props_enum(self, "lod_levels")

    def execute(self, context):
        if not get_addon_preferences(context).shared_assets_directories:
            self.report(
                {"WARNING"},
                "Paylaşılan varlık dizinleri yapılandırılmamış. Önce ayarlayın ve varlık kütüphanesini oluşturun",
            )
            return {"CANCELLED"}

        selected = set(self.lod_levels)
        if not selected:
            self.report({"WARNING"}, "LOD seviyesi seçilmedi")
            return {"CANCELLED"}

        group = active_group(context)
        num_linked, num_missing, num_skipped = instance_map_entities(
            group, entity_filter=lambda e: e.lod_level in selected
        )
        MAP_INDEX.invalidate_and_rebuild()

        parts = [f"{num_linked} nesne örneklendi"]
        if num_missing:
            parts.append(f"{num_missing} arketip varlık kütüphanesinde bulunamadı")
        if num_skipped:
            parts.append(f"{num_skipped} zaten örneklenmiş")
        self.report({"INFO"} if num_linked else {"WARNING"}, ", ".join(parts))
        return {"FINISHED"}


class SOLLUMZ_OT_map_remove_entity_instances(Operator):
    bl_idname = "sollumz.map_remove_entity_instances"
    bl_label = "Remove Instances"
    bl_description = (
        "Aktif harita grubundaki varlıkların bağlı Blender nesnelerini kaldırır ve mevcut dönüşümlerini varlık verisine geri kaydeder"
    )
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        group = active_group(context)
        return group is not None and group.entities

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        group = active_group(context)
        num_instanced = sum(1 for e in group.entities if e.linked_object is not None)
        self.layout.label(text=f"Remove {num_instanced} entity instance(s)?")

    def execute(self, context):
        group = active_group(context)
        num_removed = uninstance_map_entities(group)
        MAP_INDEX.invalidate_and_rebuild()

        if num_removed == 0:
            self.report({"INFO"}, "Kaldırılacak örneklenmiş varlık yok")
            return {"CANCELLED"}

        self.report({"INFO"}, f"{num_removed} varlık örneği kaldırıldı")
        return {"FINISHED"}


class SOLLUMZ_OT_map_import_entity_objects_from_game_installation(
    EntityObjectsFromGameInstallationOperatorBase, Operator
):
    bl_idname = "sollumz.map_import_entity_objects_from_game_installation"
    bl_description = (
        "Seçili varlıklara oyun varlık kütüphanesinden bağlı nesneleri, oyun kurulumundan tüm verileriyle (LOD, çarpışma, ışık vb.) içe aktarılan modellerle değiştir"
    )

    @classmethod
    def get_entities(cls, context):
        group = active_group(context)
        return group.entities.selected_items if group is not None else []
