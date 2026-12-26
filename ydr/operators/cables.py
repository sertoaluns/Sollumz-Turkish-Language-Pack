import bpy
from bpy.types import (
    Context,
    Operator,
    Attribute,
)
from bpy.props import (
    FloatProperty,
    FloatVectorProperty,
    IntProperty,
)
from bpy_extras.mesh_utils import edge_loops_from_edges
import numpy as np
from ..cable import (
    CableAttr,
    mesh_add_cable_attribute,
    mesh_has_cable_attribute,
    is_cable_mesh_object,
)


class CableEditRestrictedHelper:
    @classmethod
    def poll(cls, context: Context):
        cls.poll_message_set("Bir kablo drawable modeliyle Düzenleme modunda olmalısınız.")
        obj = context.active_object
        return obj is not None and obj.mode == "EDIT" and is_cable_mesh_object(obj)


class CableRestrictedHelper:
    @classmethod
    def poll(cls, context: Context):
        cls.poll_message_set("Bir kablo drawable modeli seçili olmalıdır.")
        objs = context.selected_objects
        return any(is_cable_mesh_object(obj) for obj in objs)


class CableSetAttributeBase(CableEditRestrictedHelper):
    bl_options = {"REGISTER", "UNDO"}

    attribute: CableAttr

    def execute(self, context):
        obj = context.active_object

        mode = obj.mode
        # we need to switch from Edit mode to Object mode so the selection gets updated
        bpy.ops.object.mode_set(mode="OBJECT")

        mesh = obj.data
        if not mesh_has_cable_attribute(mesh, self.attribute):
            mesh_add_cable_attribute(mesh, self.attribute)

        attr = mesh.attributes[self.attribute]
        for v in mesh.vertices:
            if not v.select:
                continue

            self.do_set_attribute(v.index, attr)

        bpy.ops.object.mode_set(mode=mode)
        return {"FINISHED"}

    def do_set_attribute(self, vertex_index: int, attr: Attribute):
        attr.data[vertex_index].value = self.value


class SOLLUMZ_OT_cable_set_radius(Operator, CableSetAttributeBase):
    bl_idname = "sollumz.cable_set_radius"
    bl_label = "Set Cable Radius"
    bl_description = f"Seçili köşelerdeki kablo yarıçapını ayarlar.\n\n{CableAttr.RADIUS.label}: {CableAttr.RADIUS.description}"

    attribute = CableAttr.RADIUS
    value: FloatProperty(
        name=CableAttr.RADIUS.label, description=CableAttr.RADIUS.description,
        min=0.0001, default=CableAttr.RADIUS.default_value,
        subtype="DISTANCE"
    )


class SOLLUMZ_OT_cable_set_diffuse_factor(Operator, CableSetAttributeBase):
    bl_idname = "sollumz.cable_set_diffuse_factor"
    bl_label = "Set Cable Diffuse Factor"
    bl_description = f"Seçili köşelerdeki kablo yayılım faktörünü ayarlar.\n\n{CableAttr.DIFFUSE_FACTOR.label}: {CableAttr.DIFFUSE_FACTOR.description}"

    attribute = CableAttr.DIFFUSE_FACTOR
    value: FloatProperty(
        name=CableAttr.DIFFUSE_FACTOR.label, description=CableAttr.DIFFUSE_FACTOR.description,
        min=0.0, max=1.0, default=CableAttr.DIFFUSE_FACTOR.default_value,
        subtype="FACTOR"
    )


class SOLLUMZ_OT_cable_set_um_scale(Operator, CableSetAttributeBase):
    bl_idname = "sollumz.cable_set_um_scale"
    bl_label = "Set Cable Micromovements Scale"
    bl_description = f"Seçili köşelerdeki kablo mikro hareket ölçeğini ayarlar.\n\n{CableAttr.UM_SCALE.label}: {CableAttr.UM_SCALE.description}"

    attribute = CableAttr.UM_SCALE
    value: FloatProperty(
        name=CableAttr.UM_SCALE.label, description=CableAttr.UM_SCALE.description,
        min=0.0, default=CableAttr.UM_SCALE.default_value
    )


class SOLLUMZ_OT_cable_set_phase_offset(Operator, CableSetAttributeBase):
    bl_idname = "sollumz.cable_set_phase_offset"
    bl_label = "Set Cable Phase Offset"
    bl_description = f"Seçili köşelerdeki kablo faz ofsetini ayarlar.\n\n{CableAttr.PHASE_OFFSET.label}: {CableAttr.PHASE_OFFSET.description}"

    attribute = CableAttr.PHASE_OFFSET
    value: FloatVectorProperty(
        name=CableAttr.PHASE_OFFSET.label, description=CableAttr.PHASE_OFFSET.description,
        size=2, min=0.0, max=1.0, default=CableAttr.PHASE_OFFSET.default_value[0:2]
    )

    def do_set_attribute(self, vertex_index: int, attr: Attribute):
        x, y = self.value
        attr.data[vertex_index].vector = x, y, 0.0


class SOLLUMZ_OT_cable_randomize_phase_offset(Operator, CableRestrictedHelper):
    bl_idname = "sollumz.cable_randomize_phase_offset"
    bl_label = "Randomize Cable Phase Offset"
    bl_description = f"Her kablo parçası için faz ofsetini farklı bir rastgele değere ayarlar (bağlı köşeler aynı rastgele değeri alır).\n\n{CableAttr.PHASE_OFFSET.label}: {CableAttr.PHASE_OFFSET.description}"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context: Context):
        for obj in context.selected_objects:
            if not is_cable_mesh_object(obj):
                continue

            mode = obj.mode
            bpy.ops.object.mode_set(mode="OBJECT")

            mesh = obj.data
            if not mesh_has_cable_attribute(mesh, CableAttr.PHASE_OFFSET):
                mesh_add_cable_attribute(mesh, CableAttr.PHASE_OFFSET)

            attr = mesh.attributes[CableAttr.PHASE_OFFSET]
            pieces = edge_loops_from_edges(mesh)
            phase_offsets = np.random.default_rng().random((len(pieces), 2))
            for i, piece in enumerate(pieces):
                x, y = phase_offsets[i]
                for vi in piece:
                    attr.data[vi].vector = x, y, 0.0

            bpy.ops.object.mode_set(mode=mode)

        return {"FINISHED"}


class SOLLUMZ_OT_cable_set_material_index(Operator, CableSetAttributeBase):
    bl_idname = "sollumz.cable_set_material_index"
    bl_label = "Set Cable Material"
    bl_description = f"Seçili köşelerdeki kablo malzeme yuvası indeksini ayarlar. Yalnızca kablo birden fazla malzeme kullanıyorsa gereklidir.\n\n{CableAttr.MATERIAL_INDEX.label}: {CableAttr.MATERIAL_INDEX.description}"

    attribute = CableAttr.MATERIAL_INDEX
    value: IntProperty(
        name=CableAttr.MATERIAL_INDEX.label, description=CableAttr.MATERIAL_INDEX.description,
        min=0, default=CableAttr.MATERIAL_INDEX.default_value,
    )
