"""Car generator preset category for map cargens."""

from pathlib import Path

import bpy

from ....shared.presets import (
    PresetCategory,
    PresetDeleteOperatorBase,
    PresetLoadOperatorBase,
    PresetPanel,
    PresetSaveOperatorBase,
    make_get_targets_from_collection,
    register_preset_category,
)
from ...context import active_cargen, active_cargens_collection


def _poll(context):
    if active_cargen(context) is None:
        return False, "Select a car generator."
    return True, ""


CARGEN_PRESET_CATEGORY = PresetCategory(
    id="cargen",
    label="Car Generator",
    game="gta5",
    bundled_defaults_path=Path(__file__).parent / "cargen_presets.json",
    get_target=active_cargen,
    get_targets=make_get_targets_from_collection(active_cargens_collection),
    poll=_poll,
)


register_preset_category(CARGEN_PRESET_CATEGORY)


class SOLLUMZ_OT_save_cargen_preset(PresetSaveOperatorBase, bpy.types.Operator):
    bl_idname = "sollumz.save_cargen_preset"
    bl_label = "Save Car Generator Preset"
    bl_description = "Mevcut araç oluşturucu özelliklerini adlandırılmış ön ayar olarak kaydet"
    category = CARGEN_PRESET_CATEGORY


class SOLLUMZ_OT_load_cargen_preset(PresetLoadOperatorBase, bpy.types.Operator):
    bl_idname = "sollumz.load_cargen_preset"
    bl_label = "Apply Car Generator Preset"
    bl_description = "Kayıtlı araç oluşturucu ön ayarını uygula"
    category = CARGEN_PRESET_CATEGORY


class SOLLUMZ_OT_delete_cargen_preset(PresetDeleteOperatorBase, bpy.types.Operator):
    bl_idname = "sollumz.delete_cargen_preset"
    bl_label = "Delete Car Generator Preset"
    bl_description = "Kayıtlı araç oluşturucu ön ayarını kaldır"
    category = CARGEN_PRESET_CATEGORY


class SOLLUMZ_PT_cargen_presets(PresetPanel, bpy.types.Panel):
    bl_label = "Car Generator Presets"

    category = CARGEN_PRESET_CATEGORY
    save_operator = SOLLUMZ_OT_save_cargen_preset.bl_idname
    load_operator = SOLLUMZ_OT_load_cargen_preset.bl_idname
    delete_operator = SOLLUMZ_OT_delete_cargen_preset.bl_idname
