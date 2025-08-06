# LipSync.py

import bpy, os, shutil

# All variables, functions, and classes from the original papagayo_lipsync.txt
# (e.g., get_shape_keys, reparar_rutas_de_textura, MeshPhonemeConfig, etc.)
# ...

def get_shape_keys(self, context):
    obj = self.target_object
    items = []
    if obj and obj.data.shape_keys:
        for key in obj.data.shape_keys.key_blocks:
            items.append((key.name, key.name, "")) # [cite: 52]
    return items if items else [("None", "None", "")] # [cite: 52]

def reparar_rutas_de_textura(carpeta_base, log_lines):
    contador = 0
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        for node in mat.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image: # [cite: 53]
                img = node.image # [cite: 53]
                ruta_actual = bpy.path.abspath(img.filepath) # [cite: 53]
                nombre_archivo = os.path.basename(ruta_actual) # [cite: 53]
                nueva_ruta = os.path.join(carpeta_base, nombre_archivo) # [cite: 53]
                if not os.path.isfile(ruta_actual) and os.path.isfile(nueva_ruta):
                    rel_path = bpy.path.relpath(nueva_ruta) # [cite: 54]
                    img.filepath = rel_path # [cite: 54]
                    img.filepath_raw = rel_path # [cite: 54]
                    img.source = 'FILE' # [cite: 54]
                    img.reload() # [cite: 54, 55]
                    log_lines.append(f"🔁 Reparada: {nombre_archivo}") # [cite: 55]
                    contador += 1 # [cite: 55]
    log_lines.append(f"🔧 Total texturas reparadas: {contador}") # [cite: 55]

def precheck_shape_key(obj, shape_key_name):
    if not obj or not obj.data.shape_keys:
        return False, "El objeto no tiene shape keys" # [cite: 56]
    key_blocks = obj.data.shape_keys.key_blocks
    shape_data = obj.data.shape_keys
    if shape_key_name not in key_blocks:
        return False, "Shape key no existe" # [cite: 56]
    if hasattr(key_blocks[shape_key_name], "mute") and key_blocks[shape_key_name].mute:
        key_blocks[shape_key_name].mute = False # [cite: 56]
    if shape_data.animation_data and shape_data.animation_data.drivers:
        for drv in shape_data.animation_data.drivers:
            if drv.data_path == f'key_blocks["{shape_key_name}"].value':
                shape_data.driver_remove(drv.data_path)
    return True, "OK"

class MeshPhonemeConfig(bpy.types.PropertyGroup):
    target_object: bpy.props.PointerProperty(type=bpy.types.Object)

    for p in ["A", "E", "I", "O", "U", "M", "FV", "AI", "MBP", "L"]: # [cite: 57]
        exec(f'''
phoneme_{p}: bpy.props.EnumProperty(items=get_shape_keys, name="{p}")
phoneme_{p}_min: bpy.props.FloatProperty(name="Min {p}", default=0.0, min=0.0, max=1.0)
phoneme_{p}_max: bpy.props.FloatProperty(name="Max {p}", default=1.0, min=0.0, max=1.0)
''') # [cite: 57]

class LipSyncProperties(bpy.types.PropertyGroup):
    dat_file: bpy.props.StringProperty(name="Archivo .dat", subtype='FILE_PATH') # [cite: 57]
    export_path: bpy.props.StringProperty(name="Exportar FBX", subtype='FILE_PATH', default="//papagayo_export.fbx") # [cite: 57]
    phoneme_objects: bpy.props.CollectionProperty(type=MeshPhonemeConfig) # [cite: 57]
    index: bpy.props.IntProperty() # [cite: 57]

class PapagayoPanel(bpy.types.Panel):
    bl_label = "Papagayo Lip Sync MultiMesh"
    bl_idname = "VIEW3D_PT_papagayo_multimesh"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Super Addon" # Changed from 'Papagayo'
    # bl_category = "Papagayo" # Old category

    def draw(self, context):
        layout = self.layout # [cite: 58]
        props = context.scene.papagayo_props # [cite: 58]

        layout.prop(props, "dat_file") # [cite: 58]
        layout.operator("papagayo.add_phoneme_config") # [cite: 58]
        layout.operator("papagayo.remove_phoneme_config") # [cite: 58]

        for i, config in enumerate(props.phoneme_objects): # [cite: 58]
            box = layout.box() # [cite: 59]
            box.label(text=f"Objeto {i+1}") # [cite: 59]
            box.prop(config, "target_object") # [cite: 59]
            for p in ["A", "E", "I", "O", "U", "M", "FV", "AI", "MBP", "L"]:
                box.prop(config, f"phoneme_{p}") # [cite: 59]
                box.prop(config, f"phoneme_{p}_min") # [cite: 59]
                box.prop(config, f"phoneme_{p}_max") # [cite: 59]

        layout.operator("papagayo.apply_multimesh") # [cite: 59]
        layout.prop(props, "export_path") # [cite: 59, 60]
        layout.operator("papagayo.export_fbx") # [cite: 60]

class AddPhonemeConfig(bpy.types.Operator):
    bl_idname = "papagayo.add_phoneme_config"
    bl_label = "Añadir objeto"
    def execute(self, context):
        context.scene.papagayo_props.phoneme_objects.add() # [cite: 60, 61]
        return {'FINISHED'} # [cite: 61]

class RemovePhonemeConfig(bpy.types.Operator):
    bl_idname = "papagayo.remove_phoneme_config"
    bl_label = "Eliminar objeto"
    def execute(self, context):
        props = context.scene.papagayo_props # [cite: 61]
        if props.phoneme_objects:
            props.phoneme_objects.remove(props.index) # [cite: 61]
            props.index = max(props.index - 1, 0) # [cite: 61]
        return {'FINISHED'} # [cite: 61]

class ApplyMultiMeshLipSync(bpy.types.Operator):
    bl_idname = "papagayo.apply_multimesh"
    bl_label = "Aplicar Lip Sync"

    def execute(self, context):
        props = context.scene.papagayo_props # [cite: 62]
        try:
            with open(bpy.path.abspath(props.dat_file), "r") as file:
                data = [line.strip().split() for line in file if len(line.strip().split()) == 2] # [cite: 62]
        except Exception as e:
            self.report({'ERROR'}, f"Error leyendo archivo: {str(e)}") # [cite: 62]
            return {'CANCELLED'} # [cite: 62]

        last_frame = max(int(frame) for frame, phoneme in data if frame.isdigit()) # [cite: 62]

        for config in props.phoneme_objects: # [cite: 62, 63]
            obj = config.target_object # [cite: 63]
            if not obj or not obj.data.shape_keys:
                self.report({'WARNING'}, f"{obj.name} inválido o sin shape keys") # [cite: 63]
                continue # [cite: 63]

            phoneme_map = {
                "A": (config.phoneme_A, config.phoneme_A_min, config.phoneme_A_max),
                "E": (config.phoneme_E, config.phoneme_E_min, config.phoneme_E_max), # [cite: 64]
                "I": (config.phoneme_I, config.phoneme_I_min, config.phoneme_I_max), # [cite: 64]
                "O": (config.phoneme_O, config.phoneme_O_min, config.phoneme_O_max), # [cite: 64]
                "U": (config.phoneme_U, config.phoneme_U_min, config.phoneme_U_max), # [cite: 64]
                "M": (config.phoneme_M, config.phoneme_M_min, config.phoneme_M_max), # [cite: 64]
                "FV": (config.phoneme_FV, config.phoneme_FV_min, config.phoneme_FV_max), # [cite: 64, 65]
                "AI": (config.phoneme_AI, config.phoneme_AI_min, config.phoneme_AI_max), # [cite: 65]
                "MBP": (config.phoneme_MBP, config.phoneme_MBP_min, config.phoneme_MBP_max), # [cite: 65]
                "L": (config.phoneme_L, config.phoneme_L_min, config.phoneme_L_max) # [cite: 65]
            }

            for phoneme, (name, min_val, max_val) in phoneme_map.items(): # [cite: 65, 66]
                if name == "None": continue # [cite: 66]
                ok, status = precheck_shape_key(obj, name) # [cite: 66]
                if not ok:
                    self.report({'WARNING'}, f"{obj.name} → {phoneme} → {status}") # [cite: 66]

            for frame, phoneme in data: # [cite: 67]
                if phoneme not in phoneme_map: continue
                name, min_val, max_val = phoneme_map[phoneme] # [cite: 67]
                if name == "None": continue # [cite: 67]
                for other in obj.data.shape_keys.key_blocks:
                    val = max_val if other.name == name else min_val # [cite: 67, 68]
                    other.value = val # [cite: 68]
                    other.keyframe_insert("value", frame=int(frame)) # [cite: 68]
            for key in obj.data.shape_keys.key_blocks.values(): # [cite: 68]
                key.value = 0.0 # [cite: 68]
                key.keyframe_insert("value", frame=last_frame + 1) # [cite: 68]

        self.report({'INFO'}, "Lip Sync aplicado") # [cite: 68, 69]
        return {'FINISHED'} # [cite: 69]

class ExportFBXOperator(bpy.types.Operator):
    bl_idname = "papagayo.export_fbx" # [cite: 69]
    bl_label = "Exportar animación FBX"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")

    def diagnostico_antes_de_exportar(self):
        reporte = []

        nla = [obj.name for obj in bpy.data.objects
               if obj.type == 'ARMATURE' and obj.animation_data and obj.animation_data.nla_tracks] # [cite: 69, 70]
        reporte.append(f"🎞️ Animaciones NLA: {', '.join(nla) if nla else 'Ninguna detectada.'}") # [cite: 70]

        sk_animadas = [] # [cite: 70]
        for obj in bpy.data.objects: # [cite: 70]
            if obj.type == 'MESH' and obj.data.shape_keys:
                anim_data = obj.data.shape_keys.animation_data
                if anim_data and anim_data.action:
                    for fcurve in anim_data.action.fcurves:
                        if fcurve.data_path.startswith("key_blocks") and fcurve.data_path.endswith("value"): # [cite: 71]
                            sk_animadas.append(obj.name) # [cite: 71]
                            break # [cite: 71]
        reporte.append(f"🗣️ Shape keys animadas: {', '.join(sk_animadas) if sk_animadas else 'Ninguna detectada.'}") # [cite: 71, 72]

        materiales_validos = [] # [cite: 72]
        for mat in bpy.data.materials: # [cite: 72]
            if mat.use_nodes:
                for node in mat.node_tree.nodes:
                    if node.type == 'TEX_IMAGE':
                        materiales_validos.append(mat.name) # [cite: 72]
                        break # [cite: 73]
        reporte.append(f"🎨 Materiales con textura: {', '.join(set(materiales_validos)) if materiales_validos else 'Ninguno detectado.'}") # [cite: 73]

        return "\n".join(reporte) # [cite: 73]

    def execute(self, context):
        if self.filepath.endswith(os.sep) or not os.path.splitext(self.filepath)[1]:
            self.filepath = os.path.join(self.filepath, "animacion_exportada.fbx") # [cite: 74]
            self.report({'WARNING'}, "Ruta incompleta. Se usará 'animacion_exportada.fbx'.") # [cite: 74]

        export_dir = os.path.dirname(bpy.path.abspath(self.filepath)) # [cite: 74]
        os.makedirs(export_dir, exist_ok=True) # [cite: 74]

        texture_dir = os.path.join(export_dir, "textures") # [cite: 74]
        os.makedirs(texture_dir, exist_ok=True) # [cite: 74]
        log_path = os.path.join(export_dir, "export_log.txt") # [cite: 74]
        log_lines = ["📋 Log de exportación FBX\n", "\n🔍 Diagnóstico previo:", self.diagnostico_antes_de_exportar()] # [cite: 74]

        carpeta_base_daz = "P:/Daz3D/My DAZ 3D Library/Runtime/Textures" # [cite: 74, 75]

        bpy.ops.object.select_all(action='DESELECT') # [cite: 75]
        for obj in bpy.data.objects: # [cite: 75]
            if obj.type in {'ARMATURE', 'MESH'} and obj.visible_get():
                obj.select_set(True) # [cite: 75]
                for slot in obj.material_slots: # [cite: 75]
                    mat = slot.material # [cite: 76]
                    if mat and mat.use_nodes: # [cite: 76]
                        for node in mat.node_tree.nodes: # [cite: 76]
                            if node.type == 'TEX_IMAGE' and node.image:
                                img = node.image # [cite: 77]
                                old_path = bpy.path.abspath(img.filepath) # [cite: 77]
                                basename = os.path.basename(old_path) # [cite: 77]
                                dest_path = os.path.join(texture_dir, basename) # [cite: 78]

                                if os.path.isfile(old_path): # [cite: 78]
                                    try:
                                        shutil.copy2(old_path, dest_path) # [cite: 79]
                                        rel_path = os.path.relpath(dest_path, export_dir) # [cite: 79]
                                        img.filepath = rel_path # [cite: 79, 80]
                                        img.filepath_raw = rel_path # [cite: 80]
                                        img.source = 'FILE' # [cite: 80, 81]
                                        img.reload() # [cite: 81]
                                        log_lines.append(f"✅ {basename} copiada y ruta actualizada.") # [cite: 81]
                                    except Exception as e:
                                        log_lines.append(f"❌ Error copiando {basename}: {str(e)}") # [cite: 82]
                                elif img.has_data: # [cite: 82, 83]
                                    try:
                                        img.save_render(dest_path) # [cite: 83]
                                        rel_path = os.path.relpath(dest_path, export_dir) # [cite: 84]
                                        img.filepath = rel_path # [cite: 84]
                                        img.filepath_raw = rel_path # [cite: 84]
                                        img.source = 'FILE' # [cite: 85]
                                        img.reload() # [cite: 85, 86]
                                        log_lines.append(f"💾 {basename} guardada desde memoria.") # [cite: 86]
                                    except Exception as e:
                                        log_lines.append(f"❌ Error guardando {basename} desde memoria: {str(e)}") # [cite: 86, 87]
                                else:
                                    nueva_ruta = os.path.join(carpeta_base_daz, basename) # [cite: 87]
                                    if os.path.isfile(nueva_ruta): # [cite: 88]
                                        try:
                                            shutil.copy2(nueva_ruta, dest_path) # [cite: 88, 89]
                                            rel_path = os.path.relpath(dest_path, export_dir) # [cite: 89]
                                            img.filepath = rel_path # [cite: 89, 90]
                                            img.filepath_raw = rel_path # [cite: 90]
                                            img.source = 'FILE' # [cite: 90, 91]
                                            img.reload() # [cite: 91]
                                            log_lines.append(f"🔁 {basename} recuperada desde carpeta base.") # [cite: 91]
                                        except Exception as e:
                                            log_lines.append(f"❌ Error recuperando {basename}: {str(e)}") # [cite: 92]
                                    else:
                                        log_lines.append(f"❌ Archivo no encontrado: {old_path}") # [cite: 93]

        log_lines.append("\n🔎 Verificación de imágenes globales:") # [cite: 93]
        for img in bpy.data.images:
            estado = "🟢 OK" if os.path.isfile(bpy.path.abspath(img.filepath)) else "🔴 Rota"
            log_lines.append(f"{estado} → {img.name} → {img.filepath}") # [cite: 93, 94]

        try:
            with open(log_path, "w", encoding="utf-8") as log_file: # [cite: 94]
                for line in log_lines:
                    log_file.write(line + "\n") # [cite: 94]
                log_file.write("\n🎯 Exportación completada correctamente.\n") # [cite: 94]
        except Exception as e:
            self.report({'WARNING'}, f"No se pudo guardar el log: {str(e)}") # [cite: 95]

        bpy.ops.export_scene.fbx(
            filepath=self.filepath, # [cite: 95]
            use_selection=True,
            apply_scale_options='FBX_SCALE_ALL',
            object_types={'ARMATURE', 'MESH'},
            bake_anim=True,
            bake_anim_use_all_actions=True, # [cite: 96]
            bake_anim_simplify_factor=0, # [cite: 96]
            add_leaf_bones=False, # [cite: 96]
            primary_bone_axis='Y', # [cite: 96]
            secondary_bone_axis='X', # [cite: 96]
            use_armature_deform_only=True, # [cite: 96]
            path_mode='RELATIVE',
            embed_textures=False,
            use_mesh_modifiers=True, # [cite: 97]
            use_mesh_modifiers_render=True # [cite: 97]
        )

        self.report({'INFO'}, f"FBX exportado con diagnóstico en: {log_path}") # [cite: 97]
        return {'FINISHED'} # [cite: 97]

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'} # [cite: 98]

papagayo_classes = [
    MeshPhonemeConfig, LipSyncProperties, PapagayoPanel,
    AddPhonemeConfig, RemovePhonemeConfig,
    ApplyMultiMeshLipSync, ExportFBXOperator
] # [cite: 98]

def register():
    for cls in papagayo_classes:
        bpy.utils.register_class(cls) # [cite: 98]
    bpy.types.Scene.papagayo_props = bpy.props.PointerProperty(type=LipSyncProperties) # [cite: 98]

def unregister():
    for cls in reversed(papagayo_classes):
        bpy.utils.unregister_class(cls) # [cite: 98]
    del bpy.types.Scene.papagayo_props # [cite: 98]

if __name__ == "__main__":
    register()