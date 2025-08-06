# FaceTrack.py

import bpy
import cv2
import mediapipe as mp
import threading
import time
import os
import math
import mathutils

# All variables, functions, and classes from the original FaceTrackAddon.txt
# (e.g., blendshape_names, get_shape_keys, FaceMapperProperties, etc.)
# ...

blendshape_names = [
    "EyeBlinkLeft", "EyeBlinkRight", "EyeWideLeft", "EyeWideRight",
    "MouthSmileLeft", "MouthSmileRight", "BrowDownLeft", "BrowDownRight",
    "MouthOpen", "MouthClose"
] # 

def get_shape_keys(self, context):
    obj = context.scene.face_mapper_props.target_object
    items = [("None", "None", "Sin asignar")]
    if obj and obj.type == 'MESH' and obj.data.shape_keys:
        for key in obj.data.shape_keys.key_blocks:
            items.append((key.name, key.name, "")) # [cite: 2]
    return items

def obtener_nombres_de_huesos(self, context):
    armature = self.armature_object
    items = [("None", "None", "Sin asignar")] # [cite: 2]
    if armature and armature.type == 'ARMATURE':
        for bone in armature.data.bones:
            items.append((bone.name, bone.name, "")) # [cite: 2]
    return items

class FaceMapperProperties(bpy.types.PropertyGroup):
    ruta_grabacion: bpy.props.StringProperty(
        name="Archivo TXT", 
        subtype='FILE_PATH'
    ) # [cite: 3]
    target_object: bpy.props.PointerProperty(
        name="Objeto con shape keys",
        type=bpy.types.Object
    ) # [cite: 3]
    armature_object: bpy.props.PointerProperty(
        name="Armature",
        type=bpy.types.Object,
        description="Selecciona el objeto Armature",
        poll=lambda self, obj: obj.type == 'ARMATURE'
    ) # [cite: 3]
    head_bone_name: bpy.props.EnumProperty(
        name="Bone de Cabeza",
        description="Hueso que recibirá rotación de cabeza",
        items=obtener_nombres_de_huesos
    ) # [cite: 4]

def registrar_blendshape_fields():
    for name in blendshape_names:
        setattr(
            FaceMapperProperties,
            f"blendshape_{name}",
            bpy.props.EnumProperty(name=name, items=get_shape_keys)
        ) # [cite: 4]

# ... Continue with all other functions and classes like precheck_shape_key, StartFaceMeshOperator, etc. ...
# Make sure to include all the code from FaceTrackAddon.txt.

def precheck_shape_key(obj, shape_key_name):
    if not obj or not obj.data.shape_keys:
        return False, "El objeto no tiene shape keys" # [cite: 5]
    key_blocks = obj.data.shape_keys.key_blocks
    shape_data = obj.data.shape_keys
    if shape_key_name not in key_blocks:
        return False, "Shape key no existe" # [cite: 5]
    shape_key = key_blocks[shape_key_name]
    if hasattr(shape_key, "mute") and shape_key.mute:
        shape_key.mute = False # [cite: 5]
    if shape_data.animation_data and shape_data.animation_data.drivers:
        for drv in shape_data.animation_data.drivers:
            if drv.data_path == f'key_blocks["{shape_key_name}"].value': # [cite: 6]
                shape_data.driver_remove(drv.data_path) # [cite: 6]
    return True, "OK" # [cite: 6]

# Global variables
stop_stream = False # [cite: 6]
thread_running = False # [cite: 6]
archivo_grabacion = None # [cite: 6]
frame_actual = 0 # [cite: 6]

class StartFaceMeshOperator(bpy.types.Operator):
    bl_idname = "wm.start_facemesh_recording"
    bl_label = "▶ Iniciar Webcam" # [cite: 6]

    def execute(self, context):
        global stop_stream, thread_running, archivo_grabacion, frame_actual # [cite: 7]
        props = context.scene.face_mapper_props
        obj = props.target_object
        ruta = props.ruta_grabacion

        if not obj or not obj.data.shape_keys or not ruta:
            self.report({'ERROR'}, "Selecciona un objeto con shape keys y una ruta válida") # [cite: 7]
            return {'CANCELLED'}

        archivo_grabacion = open(ruta, "w") # [cite: 7]
        frame_actual = 0 # [cite: 7]
        stop_stream = False # [cite: 7]

        thread = threading.Thread(target=self.face_mesh_stream, args=(context,), daemon=True) # [cite: 7]
        thread.start() # [cite: 8]
        thread_running = True # [cite: 8]
        return {'FINISHED'} # [cite: 8]
    
    def face_mesh_stream(self, context):
        global stop_stream, archivo_grabacion, frame_actual, thread_running # [cite: 8]
        props = context.scene.face_mapper_props
        obj = props.target_object

        mp_face_mesh = mp.solutions.face_mesh
        mp_drawing = mp.solutions.drawing_utils
        mp_drawing_styles = mp.solutions.drawing_styles

        cap = cv2.VideoCapture(0) # [cite: 9]

        with mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        ) as face_mesh: # [cite: 9]
            while not stop_stream and cap.isOpened():
                success, image = cap.read() # [cite: 9]
                if not success: # [cite: 10]
                    break # [cite: 10]

                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB) # [cite: 10]
                result = face_mesh.process(image_rgb) # [cite: 10]

                valores = {name: 0.0 for name in blendshape_names} # [cite: 10, 11]
                head_rot = {"HeadYaw": 0.0, "HeadPitch": 0.0, "HeadRoll": 0.0} # [cite: 11]

                if result.multi_face_landmarks:
                    lm = result.multi_face_landmarks[0].landmark

                    def to_vec(p): return [p.x, p.y, p.z] # [cite: 12]

                    try:
                        nose = to_vec(lm[1]) # [cite: 12]
                        chin = to_vec(lm[152]) # [cite: 13]
                        left = to_vec(lm[234]) # [cite: 13]
                        right = to_vec(lm[454]) # [cite: 13]
                        top = to_vec(lm[10]) # [cite: 13]

                        vec_lr = [right[i] - left[i] for i in range(3)] # [cite: 13, 14]
                        vec_ud = [chin[i] - top[i] for i in range(3)] # [cite: 14]

                        yaw = math.atan2(vec_lr[2], vec_lr[0]) # [cite: 14]
                        pitch = math.atan2(vec_ud[2], vec_ud[1]) # [cite: 14, 15]
                        roll = math.atan2(vec_lr[1], vec_lr[0]) # [cite: 15]

                        head_rot = {
                            "HeadYaw": math.degrees(yaw),
                            "HeadPitch": math.degrees(pitch), # [cite: 16]
                            "HeadRoll": math.degrees(roll) # [cite: 16]
                        } # [cite: 15, 16]
                    except IndexError:
                        pass # [cite: 17]

                    eye_left = abs(lm[159].y - lm[145].y) # [cite: 17]
                    eye_right = abs(lm[386].y - lm[374].y) # [cite: 17]
                    valores["EyeBlinkLeft"] = max(0.0, min((0.03 - eye_left) * 150, 1.0)) # [cite: 18]
                    valores["EyeBlinkRight"] = max(0.0, min((0.03 - eye_right) * 150, 1.0)) # [cite: 18]

                    mouth_width = abs(lm[291].x - lm[61].x) # [cite: 18]
                    smile = max(0.0, min((mouth_width - 0.4) * 6, 1.0)) # [cite: 18, 19]
                    valores["MouthSmileLeft"] = smile # [cite: 19]
                    valores["MouthSmileRight"] = smile # [cite: 19]

                    brow_left = lm[70].y - lm[105].y # [cite: 19]
                    brow_right = lm[300].y - lm[334].y # [cite: 19]
                    valores["BrowDownLeft"] = max(0.0, min((0.02 - brow_left) * 150, 1.0)) # [cite: 20]
                    valores["BrowDownRight"] = max(0.0, min((0.02 - brow_right) * 150, 1.0)) # [cite: 20]

                    valores["EyeWideLeft"] = max(0.0, min((eye_left - 0.04) * 50, 1.0)) # [cite: 20]
                    valores["EyeWideRight"] = max(0.0, min((eye_right - 0.04) * 50, 1.0)) # [cite: 20]
                    
                    mouth_open_dist = abs(lm[13].y - lm[14].y) # [cite: 21]
                    open_val = max(0.0, min((mouth_open_dist - 0.02) * 100, 1.0)) # [cite: 21]
                    valores["MouthOpen"] = open_val # [cite: 21]
                    valores["MouthClose"] = max(0.0, min(1.0 - open_val, 1.0)) # [cite: 21]

                if result.multi_face_landmarks: # [cite: 22]
                    for face_landmarks in result.multi_face_landmarks:
                        mp_drawing.draw_landmarks(
                            image=image, # [cite: 23]
                            landmark_list=face_landmarks,
                            connections=mp.solutions.face_mesh.FACEMESH_TESSELATION,
                            landmark_drawing_spec=None,
                            connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_tesselation_style() # [cite: 24]
                        )
                        mp_drawing.draw_landmarks(
                            image=image, # [cite: 25]
                            landmark_list=face_landmarks,
                            connections=mp.solutions.face_mesh.FACEMESH_CONTOURS,
                            landmark_drawing_spec=None,
                            connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_contours_style() # [cite: 26]
                        ) # [cite: 25, 26]

                cv2.imshow("Face Tracking Verde 🟢", image) # [cite: 27]
                if cv2.waitKey(1) & 0xFF == ord('q'): # [cite: 27]
                    break # [cite: 27]

                linea = (
                    f"{frame_actual};"
                    + ";".join([f"{k}={v:.2f}" for k, v in valores.items()]) # [cite: 28]
                    + ";"
                    + ";".join([f"{k}={v:.2f}" for k, v in head_rot.items()])
                    + "\n" # [cite: 28]
                )
                archivo_grabacion.write(linea) # [cite: 28]

                for name in blendshape_names: # [cite: 29]
                    sk_name = getattr(props, f"blendshape_{name}")
                    if sk_name != "None" and sk_name in obj.data.shape_keys.key_blocks: # [cite: 29]
                        obj.data.shape_keys.key_blocks[sk_name].value = valores[name] # [cite: 30]

                frame_actual += 1
                time.sleep(1.0 / context.scene.render.fps)

        cap.release()
        cv2.destroyAllWindows()
        archivo_grabacion.close()
        thread_running = False

class StopFaceMeshOperator(bpy.types.Operator):
    bl_idname = "wm.stop_facemesh_recording"
    bl_label = "⏹ Detener Webcam" # [cite: 31]

    def execute(self, context):
        global stop_stream
        stop_stream = True # [cite: 31]
        return {'FINISHED'}

def animacion_blink_suave(obj, sk_name, frame_inicio, intensidad):
    keyblock = obj.data.shape_keys.key_blocks[sk_name]

    for i in range(6): # [cite: 31, 32]
        valor = intensidad * (i / 5) # [cite: 31, 32]
        keyblock.value = valor # [cite: 31, 32]
        keyblock.keyframe_insert(data_path="value", frame=frame_inicio + i) # [cite: 31, 32]

    for i in range(1, 6): # [cite: 32]
        valor = intensidad * (1 - (i / 5)) # [cite: 32]
        keyblock.value = valor # [cite: 32]
        keyblock.keyframe_insert(data_path="value", frame=frame_inicio + 5 + i) # [cite: 32]
    
    keyblock.value = 0.0 # [cite: 32]

class ApplyAnimationOperator(bpy.types.Operator):
    bl_idname = "wm.apply_animation_from_txt"
    bl_label = "📤 Aplicar animación desde TXT" # [cite: 32]

    def execute(self, context):
        props = context.scene.face_mapper_props # [cite: 33]
        obj = props.target_object # [cite: 33]
        armature = props.armature_object # [cite: 33]
        bone_name = props.head_bone_name # [cite: 33]
        ruta = props.ruta_grabacion # [cite: 33]

        if not os.path.exists(ruta): # [cite: 33]
            self.report({'ERROR'}, "Archivo TXT no encontrado") # [cite: 33]
            return {'CANCELLED'} # [cite: 33]

        ultimo_frame_blink = {"EyeBlinkLeft": -1000, "EyeBlinkRight": -1000} # [cite: 33, 34]
        duracion_blink = 10 # [cite: 34]

        with open(ruta, "r") as f: # [cite: 34]
            for linea in f: # [cite: 34]
                partes = linea.strip().split(";")
                if not partes or not partes[0].isdigit():
                    continue
                frame = int(partes[0]) # [cite: 35]

                valores = {} # [cite: 35]
                for dato in partes[1:]:
                    if "=" not in dato:
                        continue
                    nombre, valor = dato.split("=") # [cite: 36]
                    try:
                        valores[nombre] = float(valor) # [cite: 36]
                    except ValueError:
                        continue # [cite: 37]

                for nombre, valor_float in valores.items():
                    if nombre not in blendshape_names:
                        continue
                    sk_name = getattr(props, f"blendshape_{nombre}") # [cite: 38]
                    if sk_name == "None" or sk_name not in obj.data.shape_keys.key_blocks:
                        continue
                    ok, msg = precheck_shape_key(obj, sk_name) # [cite: 39]
                    if not ok:
                        print(f"[Advertencia] {nombre}: {msg}") # [cite: 39]
                        continue
                    keyblock = obj.data.shape_keys.key_blocks[sk_name] # [cite: 39, 40]

                    if nombre in ["EyeBlinkLeft", "EyeBlinkRight"]: # [cite: 40]
                        if valor_float > 0.1 and frame - ultimo_frame_blink[nombre] >= duracion_blink:
                            animacion_blink_suave(obj, sk_name, frame, 1.0) # [cite: 40]
                            ultimo_frame_blink[nombre] = frame # [cite: 41]
                    else: # [cite: 41]
                        keyblock.value = valor_float # [cite: 41]
                        keyblock.keyframe_insert(data_path="value", frame=frame) # [cite: 41]
                        keyblock.value = 0.0 # [cite: 41]
                        keyblock.keyframe_insert(data_path="value", frame=frame + 1) # [cite: 42]

                if armature and bone_name != "None" and bone_name in armature.pose.bones:
                    try: # [cite: 42, 43]
                        pbone = armature.pose.bones[bone_name] # [cite: 43]

                        head_yaw = valores.get("HeadYaw", 0.0) # [cite: 43]
                        head_pitch = valores.get("HeadPitch", 0.0) # [cite: 43, 44]
                        head_roll = valores.get("HeadRoll", 0.0) # [cite: 44]

                        rot = mathutils.Euler((
                            math.radians(head_pitch),
                            math.radians(head_yaw), # [cite: 45]
                            math.radians(head_roll)
                        ), 'XYZ') # [cite: 45]

                        pbone.rotation_mode = 'XYZ' # [cite: 46]
                        pbone.rotation_euler = rot # [cite: 46]

                        pbone.keyframe_insert(data_path="rotation_euler", frame=frame) # [cite: 46]
                    except Exception as e:
                        print(f"[Error aplicando rotación al bone]: {e}") # [cite: 46]

        return {'FINISHED'} # [cite: 47]

class FaceMeshPanel(bpy.types.Panel):
    bl_label = "🎭 Face Mapper: Webcam + Animación"
    bl_idname = "VIEW3D_PT_face_mapper_panel" # [cite: 47]
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Super Addon'  # Changed from 'FaceCapture'
    # bl_category = 'FaceCapture' # Old category

    def draw(self, context):
        props = context.scene.face_mapper_props # [cite: 48]
        layout = self.layout

        layout.label(text="📁 Archivo de grabación") # [cite: 48]
        layout.prop(props, "ruta_grabacion") # [cite: 48]

        layout.separator() # [cite: 48]
        layout.label(text="🧱 Objeto con shape keys") # [cite: 48]
        layout.prop(props, "target_object") # [cite: 48]

        layout.label(text="🦴 Armature y bone para la cabeza") # [cite: 48]
        layout.prop(props, "armature_object") # [cite: 48]
        layout.prop(props, "head_bone_name") # [cite: 48]

        layout.separator() # [cite: 48]
        layout.label(text="🔗 Mapeo de blendshapes") # [cite: 48]
        for name in blendshape_names:
            layout.prop(props, f"blendshape_{name}") # [cite: 48]

        layout.separator() # [cite: 49]
        layout.operator("wm.start_facemesh_recording", icon='RENDER_STILL') # [cite: 49]
        layout.operator("wm.stop_facemesh_recording", icon='CANCEL') # [cite: 49]
        layout.separator() # [cite: 49]
        layout.operator("wm.apply_animation_from_txt", icon='ACTION') # [cite: 49]

facemapper_classes = [
    FaceMapperProperties,
    StartFaceMeshOperator,
    StopFaceMeshOperator,
    ApplyAnimationOperator,
    FaceMeshPanel,
] # [cite: 49]

def register():
    for cls in facemapper_classes:
        bpy.utils.register_class(cls) # [cite: 50]
    registrar_blendshape_fields() # [cite: 50]
    bpy.types.Scene.face_mapper_props = bpy.props.PointerProperty(type=FaceMapperProperties) # [cite: 50]

def unregister():
    for cls in reversed(facemapper_classes):
        bpy.utils.unregister_class(cls) # [cite: 50]
    del bpy.types.Scene.face_mapper_props # [cite: 50]

if __name__ == "__main__":
    register() # [cite: 50]