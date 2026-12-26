import bpy
from bpy.props import (
    EnumProperty,
    FloatVectorProperty,
    IntProperty,
    StringProperty,
)
from bpy.types import (
    Operator,
)
from mathutils import Vector

from ...shared.game_assets.asset_info import (
    AssetInfoCache,
    try_get_archetype_info_by_name,
    try_get_asset_metadata_archetype_info,
)
from ...shared.multiselection import SelectMode
from ...shared.object_hierarchy import ObjectHierarchySnapshot
from ...tools.blenderhelper import remove_number_suffix, tag_redraw
from ..context import (
    active_entities_collection,
    active_entity,
    active_entity_extension,
    active_grass_batch,
    active_group,
    active_map,
)
from ..data_revision import notify_entities_changed
from ..map_index import (
    MAP_INDEX,
    CacheObjectData,
)
from ..properties.map import MapLodLevelEnumFlagItems, MapPartitionMode, get_maps


def _parents_locked_map_entities(group, entity_uuids: set[bytes]) -> bool:
    """True if any entity in a locked container has its LOD parent in `entity_uuids`.

    Removing such parents would leave dangling parent_uuid links in a frozen container, whose
    hierarchy must round-trip as imported.
    """
    locked = {m.uuid for m in group.maps if m.incomplete_lod_hierarchy_lock}
    if not locked:
        return False
    return any(e.parent_uuid in entity_uuids and e.map_data_uuid in locked for e in group.entities)


class SOLLUMZ_OT_maps_new_group(Operator):
    bl_idname = "sollumz.maps_new_group"
    bl_label = "Create Map Group"
    bl_description = "Harita grubu oluştur"
    bl_options = {"REGISTER", "UNDO"}

    name: StringProperty(name="Name")

    def execute(self, context):
        name = self.name or "map"
        maps = get_maps(context, create_if_missing=True)
        g = maps.new_group()
        g.name = name
        m = g.new_map()
        m.name = name
        g.refresh_ui()
        return {"FINISHED"}

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)


class SOLLUMZ_OT_maps_delete_group(Operator):
    bl_idname = "sollumz.maps_delete_group"
    bl_label = "Delete Map Group"
    bl_description = "Seçili harita grubunu/gruplarını sil"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        maps = get_maps(context)
        return maps and maps.groups

    def execute(self, context):
        get_maps(context).groups.remove_selected()
        MAP_INDEX.invalidate_and_rebuild()
        return {"FINISHED"}

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        groups = list(get_maps(context).groups.iter_selected_items())
        layout = self.layout
        layout.label(text=f"Delete {len(groups)} map group(s)?")
        counts = (
            (sum(len(g.maps) for g in groups), "container(s)"),
            (sum(len(g.entities) for g in groups), "entity(s)"),
            (sum(len(g.cargens) for g in groups), "car generator(s)"),
            (sum(len(g.timecycle_modifiers) for g in groups), "timecycle modifier(s)"),
            (sum(len(g.grass_batches) for g in groups), "grass batch(es)"),
            (sum(len(g.occluders) for g in groups), "occluder(s)"),
            (sum(len(g.lod_lights) for g in groups), "LOD lights"),
        )
        for n, label in counts:
            if n > 0:
                layout.label(text=f"    {n} {label}")


class SOLLUMZ_OT_map_group_new_map_data(Operator):
    bl_idname = "sollumz.map_group_new_map_data"
    bl_label = "Create Map Data"
    bl_description = "Aktif harita grubunda harita verisi konteyneri oluştur"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_group(context) is not None

    def execute(self, context):
        group = active_group(context)

        existing_names = {m.name for m in group.maps}
        name_base = group.name
        n = 1
        while (name := f"{name_base}_{n:02d}") in existing_names:
            n += 1

        md = group.new_map()
        md.name = name

        group.refresh_ui()

        group.maps.select(len(group.maps) - 1)

        return {"FINISHED"}


class SOLLUMZ_OT_map_group_delete_map_data(Operator):
    bl_idname = "sollumz.map_group_delete_map_data"
    bl_label = "Delete Map Data"
    bl_description = "Seçili harita verisi konteynerini sil"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        md = active_map(context)
        if md is None:
            return False
        if md.incomplete_lod_hierarchy_lock:
            cls.poll_message_set("Konteynerin LOD hiyerarşisi eksik. Silinemez!")
            return False
        return True

    def execute(self, context):
        group = active_group(context)

        md_uuids = {md.uuid for md in group.maps.iter_selected_items()}

        # The multiselection may include locked containers beyond the active one checked in poll
        if any(md.incomplete_lod_hierarchy_lock for md in group.maps.iter_selected_items()):
            self.report({"ERROR"}, "Seçili bir konteyner eksik LOD hiyerarşisine sahip. Silinemez!")
            return {"CANCELLED"}

        # Deleting these containers unassigns their entities; entities in locked containers must
        # not be left with dangling LOD parent links
        deleted_entity_uuids = {e.uuid for e in group.entities if e.map_data_uuid in md_uuids}
        if _parents_locked_map_entities(group, deleted_entity_uuids):
            self.report(
                {"ERROR"},
                "Eksik LOD hiyerarşisine sahip bir konteynerdeki varlıkların LOD üst nesnesi seçili konteyner(ler)de. Silinemezler!",
            )
            return {"CANCELLED"}

        # Clear map_data_uuid on items that reference this map data
        for entity in group.entities:
            if entity.map_data_uuid in md_uuids:
                entity.map_data_uuid = b""
        for cargen in group.cargens:
            if cargen.map_data_uuid in md_uuids:
                cargen.map_data_uuid = b""
            for ref in cargen.extra_map_datas:
                if ref.map_data_uuid in md_uuids:
                    ref.map_data_uuid = b""
        for tcm in group.timecycle_modifiers:
            if tcm.map_data_uuid in md_uuids:
                tcm.map_data_uuid = b""
        for batch in group.grass_batches:
            if batch.map_data_uuid in md_uuids:
                batch.map_data_uuid = b""
        for occl in group.occluders:
            if occl.map_data_uuid in md_uuids:
                occl.map_data_uuid = b""
        for ll in group.lod_lights:
            if ll.map_data_uuid in md_uuids:
                ll.map_data_uuid = b""

        # Clear parent_uuid on children
        for m in group.maps:
            if m.parent_uuid in md_uuids:
                m.parent_uuid = b""

        group.maps.remove_selected()
        group.refresh_ui()
        return {"FINISHED"}

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(self, event)


class SOLLUMZ_OT_map_data_unlock_lod_hierarchy(Operator):
    bl_idname = "sollumz.map_data_unlock_lod_hierarchy"
    bl_label = "Unlock Incomplete LOD Hierarchy"
    bl_description = (
        "Seçili konteyner(ler)in kilidini açarak varlıklarının yeniden düzenlenmesini sağlar.\n\nBu veri kaybına yol açabilir. İçe aktarılmamış bir YMAP dosyasındaki LOD üst nesnelerine bağlı varlıklar yetim kalır.\n\nYalnızca ilgili YMAP dosyaları artık gerekmiyorsa kilidi açın"
    )
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        md = active_map(context)
        return md is not None and md.incomplete_lod_hierarchy_lock

    def execute(self, context):
        group = active_group(context)
        for md in group.maps.iter_selected_items():
            md.incomplete_lod_hierarchy_lock = False
        return {"FINISHED"}

    def invoke(self, context, event):
        if bpy.app.version >= (4, 1, 0):
            return context.window_manager.invoke_confirm(self, event, message=self.bl_description)
        else:
            return context.window_manager.invoke_confirm(self, event)


class SOLLUMZ_OT_map_group_new_entity(Operator):
    bl_idname = "sollumz.map_group_new_entity"
    bl_label = "Create Map Entity"
    bl_description = "Aktif harita grubunda harita varlığı oluştur"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_group(context) is not None

    def execute(self, context):
        group = active_group(context)
        group.new_entity()
        group.entities.select(len(group.entities) - 1)
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_delete_entity(Operator):
    bl_idname = "sollumz.map_group_delete_entity"
    bl_label = "Delete Map Entity"
    bl_description = "Seçili harita varlıklarını sil"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        group = active_group(context)
        if group is None or not group.entities:
            return False

        entity = group.entities.active_item
        if entity is not None and group.is_map_locked(entity.map_data_uuid):
            cls.poll_message_set("Varlığın konteyneri eksik LOD hiyerarşisine sahip. Silinemez!")
            return False

        return True

    def execute(self, context):
        group = active_group(context)

        selected = list(group.entities.iter_selected_items())
        if any(group.is_map_locked(e.map_data_uuid) for e in selected):
            self.report({"ERROR"}, "Seçili bir varlığın konteyneri eksik LOD hiyerarşisine sahip. Silinemez!")
            return {"CANCELLED"}

        # Entities in locked containers must not be left with dangling LOD parent links
        if _parents_locked_map_entities(group, {e.uuid for e in selected}):
            self.report(
                {"ERROR"},
                "Eksik LOD hiyerarşisine sahip bir konteynerdeki varlıkların LOD üst nesnesi seçimde. Silinemez!",
            )
            return {"CANCELLED"}

        # TODO(ymap): delete entity should delete linked objects
        group.entities.remove_selected()
        MAP_INDEX.invalidate_and_rebuild()
        notify_entities_changed()
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_new_cargen(Operator):
    bl_idname = "sollumz.map_group_new_cargen"
    bl_label = "Create Map Car Generator"
    bl_description = "Aktif harita grubunda araç oluşturucu oluştur"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_group(context) is not None

    def execute(self, context):
        group = active_group(context)
        group.new_cargen()
        group.cargens.select(len(group.cargens) - 1)
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_delete_cargen(Operator):
    bl_idname = "sollumz.map_group_delete_cargen"
    bl_label = "Delete Map Car Generator"
    bl_description = "Seçili araç oluşturucu(ları) sil"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        group = active_group(context)
        return group is not None and group.cargens

    def execute(self, context):
        # TODO(ymap): delete cargen should delete linked collections and objects
        active_group(context).cargens.remove_selected()
        MAP_INDEX.invalidate_and_rebuild()
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_new_tcm(Operator):
    bl_idname = "sollumz.map_group_new_tcm"
    bl_label = "Create Map Timecycle Modifier"
    bl_description = "Aktif harita grubunda zaman döngüsü değiştirici oluştur"
    bl_options = {"REGISTER", "UNDO"}

    location: FloatVectorProperty(name="Location", default=(0.0, 0.0, 0.0), size=3, subtype="XYZ")
    size: FloatVectorProperty(name="Size", default=(10.0, 10.0, 5.0), size=3, subtype="XYZ")

    @classmethod
    def poll(cls, context):
        return active_group(context) is not None

    def execute(self, context):
        group = active_group(context)
        tcm = group.new_tcm()
        tcm.location = self.location
        tcm.size = self.size
        group.timecycle_modifiers.select(len(group.timecycle_modifiers) - 1)
        return {"FINISHED"}

    def invoke(self, context, event):
        self.location = context.scene.cursor.location
        return self.execute(context)


class SOLLUMZ_OT_map_group_delete_tcm(Operator):
    bl_idname = "sollumz.map_group_delete_tcm"
    bl_label = "Delete Map Timecycle Modifier"
    bl_description = "Seçili zaman döngüsü değiştiricilerini sil"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        group = active_group(context)
        return group is not None and group.timecycle_modifiers

    def execute(self, context):
        active_group(context).timecycle_modifiers.remove_selected()
        MAP_INDEX.invalidate_and_rebuild()
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_new_grass_batch(Operator):
    bl_idname = "sollumz.map_group_new_grass_batch"
    bl_label = "Create Map Grass Batch"
    bl_description = "Aktif harita grubunda çim kümesi oluştur"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_group(context) is not None

    def execute(self, context):
        group = active_group(context)
        group.new_grass_batch()
        group.grass_batches.select(len(group.grass_batches) - 1)
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_delete_grass_batch(Operator):
    bl_idname = "sollumz.map_group_delete_grass_batch"
    bl_label = "Delete Map Grass Batch"
    bl_description = "Seçili çim kümesini/kümelerini sil"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        group = active_group(context)
        return group is not None and group.grass_batches

    def execute(self, context):
        # TODO(ymap): delete grass batch should delete linked objects
        active_group(context).grass_batches.remove_selected()
        MAP_INDEX.invalidate_and_rebuild()
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_new_grass_template(Operator):
    bl_idname = "sollumz.map_group_new_grass_template"
    bl_label = "Create Map Grass Template"
    bl_description = "Aktif çim kümesinde çim şablonu oluştur"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_grass_batch(context) is not None

    def execute(self, context):
        batch = active_grass_batch(context)
        batch.templates.add()
        batch.templates.select(len(batch.templates) - 1)
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_delete_grass_template(Operator):
    bl_idname = "sollumz.map_group_delete_grass_template"
    bl_label = "Delete Map Grass Template"
    bl_description = "Seçili çim şablonu/şablonlarını sil"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        batch = active_grass_batch(context)
        return batch is not None and batch.templates

    def execute(self, context):
        active_grass_batch(context).templates.remove_selected()
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_new_occluder(Operator):
    bl_idname = "sollumz.map_group_new_occluder"
    bl_label = "Create Map Occluder"
    bl_description = "Aktif harita grubunda kapatıcı oluştur"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_group(context) is not None

    def execute(self, context):
        group = active_group(context)
        group.new_occluder()
        group.occluders.select(len(group.occluders) - 1)
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_delete_occluder(Operator):
    bl_idname = "sollumz.map_group_delete_occluder"
    bl_label = "Delete Map Occluder"
    bl_description = "Seçili kapatıcı(ları) sil"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        group = active_group(context)
        return group is not None and group.occluders

    def execute(self, context):
        # TODO(ymap): delete occluder should delete linked objects
        active_group(context).occluders.remove_selected()
        MAP_INDEX.invalidate_and_rebuild()
        return {"FINISHED"}


class SOLLUMZ_OT_map_occluder_remove_extra_linked_object(Operator):
    bl_idname = "sollumz.map_occluder_remove_extra_linked_object"
    bl_label = "Remove Linked Object"
    bl_description = "Bu ek bağlı nesneyi kaldır"
    bl_options = {"UNDO"}

    index: IntProperty(name="Index", min=0, options={"HIDDEN"})

    @classmethod
    def poll(cls, context):
        group = active_group(context)
        return group is not None and group.occluders

    def execute(self, context):
        group = active_group(context)
        occl = group.occluders.active_item
        if occl is None or not (0 <= self.index < len(occl.extra_linked_objects)):
            return {"CANCELLED"}

        occl.extra_linked_objects.remove(self.index)
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_new_lod_lights(Operator):
    bl_idname = "sollumz.map_group_new_lod_lights"
    bl_label = "Create Map LOD Lights"
    bl_description = "Aktif harita grubunda LOD ışıkları oluştur"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_group(context) is not None

    def execute(self, context):
        group = active_group(context)
        group.new_lod_lights()
        group.lod_lights.select(len(group.lod_lights) - 1)
        return {"FINISHED"}


class SOLLUMZ_OT_map_group_delete_lod_lights(Operator):
    bl_idname = "sollumz.map_group_delete_lod_lights"
    bl_label = "Delete Map LOD Lights"
    bl_description = "Seçili LOD ışıklarını sil"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        group = active_group(context)
        return group is not None and group.lod_lights

    def execute(self, context):
        # TODO(ymap): delete lod lights should delete linked objects
        active_group(context).lod_lights.remove_selected()
        MAP_INDEX.invalidate_and_rebuild()
        return {"FINISHED"}


class SOLLUMZ_OT_map_generate_partitions(Operator):
    bl_idname = "sollumz.map_generate_partitions"
    bl_label = "Generate Partitions"
    bl_description = "Seçili harita için otomatik bölümlenmiş yaprak harita verilerini oluştur veya yenile"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        md = active_map(context)
        if md is None or md.partition_mode != MapPartitionMode.AUTO.name:
            return False
        if md.incomplete_lod_hierarchy_lock:
            cls.poll_message_set("Konteynerin LOD hiyerarşisi eksik. Bölümleme devre dışı bırakıldı!")
            return False
        return True

    def execute(self, context):
        from ..partitioning import PartitioningSettings, generate_partitions

        settings = PartitioningSettings()

        group = active_group(context)
        md = active_map(context)
        generate_partitions(group, md, settings)
        return {"FINISHED"}


class SOLLUMZ_OT_map_collapse_to_auto(Operator):
    bl_idname = "sollumz.map_collapse_to_auto"
    bl_label = "Collapse to Auto"
    bl_description = "Yaprak alt öğelerdeki öğeleri bu harita verisine geri birleştir ve otomatik bölümleme moduna geç"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        md = active_map(context)
        if md is None or md.partition_mode != MapPartitionMode.NONE.name:
            return False
        if md.incomplete_lod_hierarchy_lock:
            cls.poll_message_set("Konteynerin LOD hiyerarşisi eksik. Bölümleme devre dışı bırakıldı!")
            return False
        group = active_group(context)
        if group is not None:
            # collapse_to_auto removes ALL leaf children (not just auto-generated ones) and moves
            # their items into this container, so no leaf child may be locked
            parent_uuids = {m.parent_uuid for m in group.maps if m.parent_uuid}
            md_uuid = md.uuid
            for m in group.maps:
                if m.parent_uuid == md_uuid and m.uuid not in parent_uuids and m.incomplete_lod_hierarchy_lock:
                    cls.poll_message_set(f"Konteyner '{m.name}' eksik LOD hiyerarşisine sahip. Birleştirilemez!")
                    return False
        return True

    def execute(self, context):
        from ..partitioning import collapse_to_auto

        group = active_group(context)
        md = active_map(context)
        collapse_to_auto(group, md)
        return {"FINISHED"}


class SOLLUMZ_OT_map_convert_to_manual(Operator):
    bl_idname = "sollumz.map_convert_to_manual"
    bl_label = "Convert to Manual"
    bl_description = "Manuel moda geç. Otomatik oluşturulan yapraklar normal harita verisi olur"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        md = active_map(context)
        if md is None or md.partition_mode != MapPartitionMode.AUTO.name:
            return False
        if md.incomplete_lod_hierarchy_lock:
            cls.poll_message_set("Konteynerin LOD hiyerarşisi eksik. Bölümleme devre dışı bırakıldı!")
            return False
        return True

    def execute(self, context):
        from ..partitioning import convert_to_manual

        group = active_group(context)
        md = active_map(context)
        convert_to_manual(group, md)
        group.refresh_ui()
        return {"FINISHED"}


class SOLLUMZ_OT_map_auto_assign_unassigned(Operator):
    bl_idname = "sollumz.map_auto_assign_unassigned"
    bl_label = "Auto-Assign Unassigned Items"
    bl_description = "Harita verisi olmayan öğeleri konumsal yakınlığa göre en yakın yaprak harita verisine ata"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        # Locked containers are excluded as assignment targets in auto_assign_unassigned, so the
        # operator itself is safe to run on groups with an incomplete LOD hierarchy
        group = active_group(context)
        return group is not None and bool(group.maps)

    def execute(self, context):
        from ..partitioning import auto_assign_unassigned

        group = active_group(context)
        auto_assign_unassigned(group)
        return {"FINISHED"}


class SOLLUMZ_OT_map_calculate_extents(Operator):
    bl_idname = "sollumz.map_calculate_extents"
    bl_label = "Calculate Extents"
    bl_description = "Seçili konteyner(ler)in atanmış öğelerinden varlık ve akış sınırlarını yeniden hesapla"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_map(context) is not None

    def execute(self, context):
        from ..extents import update_maps_extents

        group = active_group(context)
        map_uuids = [md.uuid for md in group.maps.iter_selected_items()]
        num_updated = update_maps_extents(group, map_uuids)
        if num_updated == 0:
            self.report({"WARNING"}, "Seçili konteyner(ler)e atanmış öğe yok. Sınırlar değiştirilmedi")
        return {"FINISHED"}


class SOLLUMZ_OT_map_add_obj_as_entity(Operator):
    bl_idname = "sollumz.map_add_obj_as_entity"
    bl_label = "Add Object(s) as Entity"
    bl_description = "Seçili nesnelerden Harita Varlıkları oluştur (bağlı nesneyi otomatik ayarlar)"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_group(context) is not None and len(context.selected_objects) > 0

    def execute(self, context):
        group = active_group(context)

        first_new_entity_index = len(group.entities)

        cache = AssetInfoCache()
        for obj in context.selected_objects:
            existing_entity = self._get_entity_using_obj(obj, group)

            if existing_entity is not None:
                self.report(
                    {"INFO"},
                    f"'{obj.name}' nesnesi zaten '{existing_entity.archetype_name}' varlığına bağlı! Atlanıyor...",
                )
                continue

            entity = group.new_entity()
            entity.archetype_name = remove_number_suffix(obj.name).lower()

            transform = obj.matrix_world
            location, rotation, scale = transform.decompose()
            entity.position = location
            entity.rotation = rotation
            entity.scale_xy = scale.x
            entity.scale_z = scale.z

            archetype_info = (
                try_get_asset_metadata_archetype_info(obj, cache=cache)
                if obj is not None
                else try_get_archetype_info_by_name(entity.archetype_name, cache=cache)
            )
            if archetype_info and archetype_info.type == "MLO":
                entity.is_mlo = True
                entity.mlo_num_exit_portals = archetype_info.mlo_num_exit_portals

            entity.linked_object = obj

        last_new_entity_index = len(group.entities) - 1
        if first_new_entity_index <= last_new_entity_index and first_new_entity_index < len(group.entities):
            group.entities.select(first_new_entity_index)
            group.entities.select(last_new_entity_index, SelectMode.EXTEND)

        return {"FINISHED"}

    def _get_entity_using_obj(self, obj, group):
        for entity in group.entities:
            if entity.linked_object == obj:
                return entity
        return None


class SOLLUMZ_OT_map_mlo_instance_calc_num_exit_portals(Operator):
    bl_idname = "sollumz.map_mlo_instance_calc_num_exit_portals"
    bl_label = "Calculate Number of Exit Portals"
    bl_description = "Bu MLO örneğinin çıkış portalı sayısını hesapla"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_entities_collection(context)

    def execute(self, context):
        entities = active_entities_collection(context)
        cache = AssetInfoCache()
        for entity in entities.iter_selected_items():
            if not entity.is_mlo:
                continue

            obj = entity.linked_object
            archetype_info = (
                try_get_asset_metadata_archetype_info(obj, cache=cache)
                if obj is not None
                else try_get_archetype_info_by_name(entity.archetype_name, cache=cache)
            )
            if archetype_info:
                entity.mlo_num_exit_portals = archetype_info.mlo_num_exit_portals

        return {"FINISHED"}


class SOLLUMZ_OT_map_highlight_map_data_entities(Operator):
    bl_idname = "sollumz.map_highlight_map_data_entities"
    bl_label = "Highlight Entities"
    bl_description = "Seçili konteynere ait tüm varlıkları görünüm alanında geçici olarak vurgula"

    @classmethod
    def poll(cls, context):
        return active_map(context) is not None

    def execute(self, context):
        from ..overlays.map_data_highlight import _handler

        group = active_group(context)
        md = active_map(context)
        if md is None or _handler is None:
            self.report({"WARNING"}, "Harita verisi seçilmedi")
            return {"CANCELLED"}

        md_uuid = md.uuid
        positions = []
        for entity in group.entities:
            if entity.map_data_uuid == md_uuid:
                obj = entity.linked_object
                pos = tuple(obj.matrix_world.translation) if obj is not None else tuple(entity.position)
                positions.append(pos)

        if not positions:
            self.report({"INFO"}, "Bu konteyner için varlık bulunamadı")
            return {"CANCELLED"}

        _handler.start_flash(positions)
        return {"FINISHED"}


class SOLLUMZ_OT_map_go_to_entity(Operator):
    bl_idname = "sollumz.map_go_to_entity"
    bl_label = "Go To Entity"
    bl_description = "Aktif varlığa git ve tüm seçili varlıkların bağlı nesnelerini seç"
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        return active_entities_collection(context)

    def execute(self, context):
        entities = active_entities_collection(context)
        active = entities.active_item if entities else None

        if not active:
            return {"CANCELLED"}

        active_obj = active.linked_object
        context.region_data.view_location = (
            active_obj.matrix_world.translation if active_obj is not None else active.position
        )

        bpy.ops.object.select_all(action="DESELECT")

        view_layer_objects = set(o.name for o in context.view_layer.objects)
        for entity in entities.iter_selected_items():
            obj = entity.linked_object
            if obj is not None and obj.name in view_layer_objects:
                obj.select_set(True)

        if active_obj is not None and active_obj.name in view_layer_objects:
            context.view_layer.objects.active = active_obj

        return {"FINISHED"}


MapEntityLodCategoryEnumFlagItems = (("ORPHAN_HD", "Orphan HD", "", 1),) + MapLodLevelEnumFlagItems
MapEntityVisibilityScopeEnumItems = (
    ("ACTIVE", "Active Map Group", "Yalnızca aktif harita grubundaki varlıkları etkile"),
    ("ALL", "All Map Groups", "Tüm harita gruplarındaki varlıkları etkile"),
)


def _apply_entities_visibility(context, groups, lod_categories: set[str], hide: bool) -> int:
    """Hide/show the linked object (and its children) of every entity in `groups` whose LOD category
    is in `lod_categories`. Returns number of entities affected.
    """

    def _entity_lod_category(entity) -> str:
        return "ORPHAN_HD" if entity.is_orphan_hd else entity.lod_level

    h = ObjectHierarchySnapshot.for_scene()
    view_layer_objects = set(o.name for o in context.view_layer.objects)
    num_affected = 0
    for group in groups:
        if group is None:
            continue

        for entity in group.entities:
            if _entity_lod_category(entity) not in lod_categories:
                continue

            obj = entity.linked_object
            if obj is None:
                continue

            for o in (obj, *h.get_children_recursive(obj)):
                if o.name in view_layer_objects:
                    o.hide_set(hide)

            num_affected += 1

    return num_affected


class SOLLUMZ_OT_map_hide_entities(Operator):
    bl_idname = "sollumz.map_hide_entities"
    bl_label = "Hide Entities"
    bl_description = "Seçili LOD seviyelerindeki harita varlıklarının bağlı nesnelerini gizle"
    bl_options = {"REGISTER", "UNDO"}

    lod_levels: EnumProperty(
        name="LOD Levels",
        description="Yalnızca seçili LOD seviyelerindeki varlıkları gizle",
        items=MapEntityLodCategoryEnumFlagItems,
        options={"ENUM_FLAG"},
        default={item[0] for item in MapEntityLodCategoryEnumFlagItems},  # all levels
    )
    scope: EnumProperty(
        name="Scope",
        description="Varlıkları etkilenecek harita grupları",
        items=MapEntityVisibilityScopeEnumItems,
        default="ACTIVE",
    )

    @classmethod
    def poll(cls, context):
        return get_maps(context) is not None

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout
        layout.label(text="LOD Levels")
        layout.props_enum(self, "lod_levels")
        layout.separator()
        layout.label(text="Scope")
        layout.row().prop(self, "scope", expand=True)

    def execute(self, context):
        selected = set(self.lod_levels)
        if not self.options.is_repeat and not selected:
            self.report({"WARNING"}, "LOD seviyesi seçilmedi")
            return {"CANCELLED"}

        groups = list(get_maps(context).groups) if self.scope == "ALL" else [active_group(context)]
        num_hidden = _apply_entities_visibility(context, groups, selected, hide=True)

        self.report({"INFO"} if num_hidden else {"WARNING"}, f"{num_hidden} varlık nesnesi gizlendi")
        return {"FINISHED"}


class SOLLUMZ_OT_map_show_entities(Operator):
    bl_idname = "sollumz.map_show_entities"
    bl_label = "Show Entities"
    bl_description = "Seçili LOD seviyelerindeki harita varlıklarının bağlı nesnelerini göster"
    bl_options = {"REGISTER", "UNDO"}

    lod_levels: EnumProperty(
        name="LOD Levels",
        description="Yalnızca seçili LOD seviyelerindeki varlıkları göster",
        items=MapEntityLodCategoryEnumFlagItems,
        options={"ENUM_FLAG"},
        default={item[0] for item in MapEntityLodCategoryEnumFlagItems},  # all levels
    )
    scope: EnumProperty(
        name="Scope",
        description="Varlıkları etkilenecek harita grupları",
        items=MapEntityVisibilityScopeEnumItems,
        default="ACTIVE",
    )

    @classmethod
    def poll(cls, context):
        return get_maps(context) is not None

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout
        layout.label(text="LOD Levels")
        layout.props_enum(self, "lod_levels")
        layout.separator()
        layout.label(text="Scope")
        layout.row().prop(self, "scope", expand=True)

    def execute(self, context):
        selected = set(self.lod_levels)
        if not self.options.is_repeat and not selected:
            self.report({"WARNING"}, "LOD seviyesi seçilmedi")
            return {"CANCELLED"}

        groups = list(get_maps(context).groups) if self.scope == "ALL" else [active_group(context)]
        num_shown = _apply_entities_visibility(context, groups, selected, hide=False)

        self.report({"INFO"} if num_shown else {"WARNING"}, f"{num_shown} varlık nesnesi gösterildi")
        return {"FINISHED"}


# TODO(ymap): support other map items in sollumz.map_view_object_in_sidebar
class SOLLUMZ_OT_map_view_object_in_sidebar(Operator):
    bl_idname = "sollumz.map_view_object_in_sidebar"
    bl_label = "View in Sidebar"
    bl_description = ""
    bl_options = {"UNDO"}

    @classmethod
    def poll(cls, context):
        aobj = context.active_object
        return aobj is not None and MAP_INDEX.is_ready and get_maps(context)

    def _lookup_cache(self, obj):
        c = MAP_INDEX.find_by_id(obj)
        if c is None:
            for coll in obj.users_collection:
                c = MAP_INDEX.find_by_id(coll)
                if c is not None:
                    break

        return c

    def execute(self, context):
        aobj = context.active_object
        active_cache = self._lookup_cache(aobj)
        if active_cache is None:
            self.report({"WARNING"}, f"'{aobj.name}' nesnesi hiçbir haritada kullanılmıyor.")
            return {"CANCELLED"}

        selected_cache = [
            c
            for o in context.selected_objects
            if o != aobj
            and (c := self._lookup_cache(o))
            and c.map_group_uuid == active_cache.map_group_uuid
            and c.data_type == active_cache.data_type
        ]

        maps = get_maps(context)
        group_index = maps.find_group_index(active_cache.map_group_uuid)
        group = maps.groups[group_index]

        maps.groups.select(group_index)
        match active_cache.data_type:
            case CacheObjectData.ENTITY:
                from ..ui.entities import SOLLUMZ_PT_map_entities

                entity_indices = [MAP_INDEX.try_get_entity(active_cache.data_uuid).index] + [
                    MAP_INDEX.try_get_entity(c.data_uuid).index for c in selected_cache
                ]
                group.entities.select_many(entity_indices)
                SOLLUMZ_PT_map_entities.make_active_tab()

            case CacheObjectData.CARGEN:
                from ..ui.cargens import SOLLUMZ_PT_map_cargens

                cargen_uuids = [active_cache.data_uuid] + [
                    c.data_uuid for c in selected_cache if c.data_uuid != active_cache.data_uuid
                ]
                cargen_indices_by_uuid = {cg.uuid: i for i, cg in enumerate(group.cargens)}
                cargen_indices = [cargen_indices_by_uuid[uuid] for uuid in cargen_uuids]
                group.cargens.select_many(cargen_indices)
                SOLLUMZ_PT_map_cargens.make_active_tab()

            case CacheObjectData.GRASS_BATCH:
                pass
            case CacheObjectData.OCCLUDER:
                pass
            case CacheObjectData.LOD_LIGHTS:
                pass

        tag_redraw(context, space_type="VIEW_3D", region_type="UI")

        return {"FINISHED"}


class SOLLUMZ_OT_map_entity_add_extension(Operator):
    """Add an extension to the entity"""

    bl_idname = "sollumz.map_entity_add_extension"
    bl_options = {"UNDO"}
    bl_label = "Add Extension"

    @classmethod
    def poll(cls, context):
        return active_entity(context) is not None

    def execute(self, context):
        selected_entity = active_entity(context)
        selected_entity.new_extension()
        return {"FINISHED"}


class SOLLUMZ_OT_map_entity_delete_extension(Operator):
    """Delete the selected extension from the entity"""

    bl_idname = "sollumz.map_entity_delete_extension"
    bl_options = {"UNDO"}
    bl_label = "Delete Extension"

    @classmethod
    def poll(cls, context):
        return active_entity_extension(context) is not None

    def execute(self, context):
        selected_entity = active_entity(context)
        selected_entity.delete_selected_extension()
        return {"FINISHED"}


class SOLLUMZ_OT_map_entity_duplicate_extension(Operator):
    """Duplicate the selected extension in the entity"""

    bl_idname = "sollumz.map_entity_duplicate_extension"
    bl_options = {"UNDO"}
    bl_label = "Duplicate Extension"

    @classmethod
    def poll(cls, context):
        return active_entity_extension(context) is not None

    def execute(self, context):
        selected_entity = active_entity(context)
        selected_entity.duplicate_selected_extension()
        return {"FINISHED"}
