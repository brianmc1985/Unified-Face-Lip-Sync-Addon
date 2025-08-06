# Unified Face & Lip Sync Addon for Blender

## Overview

The **Unified Face & Lip Sync Addon** for Blender combines two powerful animation tools into a single, convenient package:

1. **Face Mapper:** Real-time face tracking from your webcam to drive blendshapes and head bone rotation on your 3D characters.

2. **Papagayo Lip Sync MultiMesh:** Synchronize lip movements across multiple mesh objects using Papagayo `.dat` files, with advanced features like texture path repair and FBX export with diagnostic logging.

This addon aims to streamline your character animation workflow within Blender, making it easier to bring your characters to life with expressive facial animations and accurate lip sync.

* **Author:** Bruno

* **Version:** 1.0

* **Blender Compatibility:** 4.5.0 and above

* **Category:** Animation (appears under the "Super Addon" tab in the N-Panel)

## Features

### Face Mapper (Webcam Face Tracking)

* **Real-time Tracking:** Capture facial expressions from your webcam and apply them directly to your character's blendshapes.

* **Head Rotation:** Track and apply head rotation to a specified bone in your armature.

* **Recording:** Save webcam tracking data to a `.txt` file for later use.

* **Animation Application:** Load recorded `.txt` files to apply facial and head animations to your character.

* **Smooth Blinks:** Includes a function for smoother blink animations.

### Papagayo Lip Sync MultiMesh

* **Multi-Object Lip Sync:** Apply lip sync from Papagayo `.dat` files to multiple mesh objects simultaneously.

* **Customizable Phoneme Mapping:** Map Papagayo phonemes (A, E, I, O, U, M, FV, AI, MBP, L) to specific shape keys on your meshes.

* **Min/Max Values:** Fine-tune the intensity of each phoneme's influence on shape keys.

* **Pre-check System:** Verifies shape key existence and unmutes them if necessary before applying animation.

* **FBX Export with Diagnostics:** Export your animated character to FBX format, including:

  * Automatic copying of used textures to an `textures` subfolder relative to the FBX.

  * Attempted repair of broken texture paths during export.

  * A diagnostic log (`export_log.txt`) detailing NLA animations, animated shape keys, and texture status.

## Installation

1. **Download the Addon:** Download the latest release of the addon as a `.zip` file from the GitHub repository.

   * Make sure the downloaded file structure is `Unified Face & Lip Sync Addon.zip` containing the `Unified Face & Lip Sync Addon` folder, which then contains `__init__.py`, `FaceTrack.py`, and `LipSync.py`.

2. **Open Blender:** Launch Blender.

3. **Go to Preferences:** Navigate to `Edit` > `Preferences`.

4. **Install Addon:** In the Preferences window, go to the `Add-ons` tab. Click the `Install...` button.

5. **Select Zip File:** Browse to the downloaded `Unified Face & Lip Sync Addon.zip` file and select it. Click `Install Add-on`.

6. **Enable Addon:** After installation, the addon should appear in the list. Enable it by checking the checkbox next to `Animation: Unified Face & Lip Sync Addon`.

7. **Save Preferences (Optional but Recommended):** Click `Save Preferences` to ensure the addon remains enabled for future Blender sessions.

## Dependencies

The Face Mapper section of this addon relies on external Python libraries that are **not** included with Blender by default. You will need to install them manually into your Blender's Python environment.

**Required Libraries:**

* `opencv-python`

* `mediapipe`

### How to Install Dependencies

1. **Locate Blender's Python:**

   * Open Blender.

   * Go to `Edit` > `Preferences` > `File Paths`.

   * Under `Data`, find the path to your Blender installation.

   * Navigate to `[Blender Installation Path]\version\python\bin`. For example, `C:\Program Files\Blender Foundation\Blender 4.0\4.0\python\bin`.

2. **Open Command Prompt/Terminal:**

   * **Windows:** Open Command Prompt (CMD) or PowerShell.

   * **macOS/Linux:** Open Terminal.

3. **Navigate to Blender's Python `bin` directory:**
cd "[Blender Installation Path]\version\python\bin"


(Replace `[Blender Installation Path]\version` with your actual path, e.g., `C:\Program Files\Blender Foundation\Blender 4.0\4.0`)

4. **Install pip (if not already installed):**

python.exe -m ensurepip


5. **Install Libraries:**

python.exe -m pip install opencv-python mediapipe


* On macOS/Linux, you might use `python3 -m pip install ...` or `python -m pip install ...` depending on your system's Python setup.

After installing the dependencies, restart Blender.

## Usage

Once installed and enabled, you will find the addon's panels in the 3D Viewport's N-Panel (press `N` to toggle it). Look for the **"Super Addon"** tab.

### Face Mapper: Webcam + Animación

This section allows you to capture and apply facial animations.

1. **Prepare your Character:**

* Select a **Mesh Object** that has `Shape Keys` (blendshapes) for facial expressions.

* Select an **Armature Object** if you want to animate head rotation.

* Select the specific **Head Bone** within the armature that controls the head.

2. **Map Blendshapes:**

* In the "🔗 Mapeo de blendshapes" section, map each listed blendshape name (e.g., `EyeBlinkLeft`, `MouthOpen`) to the corresponding shape key on your `target_object`. If you don't have a specific shape key, leave it as "None".

3. **Set Recording Path:**

* In "📁 Archivo de grabación", specify a `.txt` file path where the webcam data will be recorded.

4. **Real-time Tracking & Recording:**

* Click `▶ Iniciar Webcam` to start the webcam feed. A new window will appear showing your face with landmarks.

* Your facial movements will be applied in real-time to your character's blendshapes and head bone.

* The data will also be recorded to the specified `.txt` file.

* To stop the webcam and recording, click `⏹ Detener Webcam` or press `Q` in the webcam window.

5. **Apply Animation from TXT:**

* After recording, you can close the webcam and apply the animation from the saved `.txt` file.

* Ensure your `ruta_grabacion` points to the correct `.txt` file.

* Click `📤 Aplicar animación desde TXT`. The addon will read the file and apply keyframes to your character's blendshapes and head bone.

### Papagayo Lip Sync MultiMesh

This section automates lip synchronization using Papagayo `.dat` files.

1. **Prepare Papagayo Data:**

* Generate a `.dat` file from your audio and phoneme analysis using Papagayo software.

2. **Set DAT File Path:**

* In the "Papagayo Lip Sync MultiMesh" section, specify the path to your `.dat` file using the "Archivo .dat" field.

3. **Add Target Objects:**

* Click `Añadir objeto` to add a configuration slot for a mesh object. You can add multiple objects.

* For each added "Objeto", select the `target_object` (your character's mesh with shape keys).

4. **Map Phonemes to Shape Keys:**

* For each object, map the Papagayo phonemes (A, E, I, O, U, M, FV, AI, MBP, L) to the corresponding shape keys on your mesh.

* Adjust `Min` and `Max` values for each phoneme to control the range of its influence.

5. **Apply Lip Sync:**

* Click `Aplicar Lip Sync`. The addon will read the `.dat` file and apply keyframes to the mapped shape keys of all configured objects.

6. **Export FBX Animation:**

* In "Exportar FBX", specify the desired output path for your FBX file.

* Click `Exportar animación FBX`.

* The addon will export the selected armature and mesh objects, bake animations, and attempt to manage textures by copying them to a `textures` subfolder and repairing paths.

* A diagnostic log (`export_log.txt`) will be created in the export directory, providing details about the export process, NLA tracks, animated shape keys, and texture status.

## Troubleshooting

* **Webcam Not Starting / No Landmarks:**

* Ensure `opencv-python` and `mediapipe` are correctly installed in Blender's Python environment (see Dependencies section).

* Check if your webcam is working and not being used by another application.

* Grant camera permissions to Blender if prompted by your operating system.

* **"Shape key no existe" / "El objeto no tiene shape keys":**

* Make sure the selected `target_object` is a mesh and actually has shape keys defined.

* Verify that the names you are mapping in the addon settings exactly match the names of your shape keys in Blender.

* **Animations Not Appearing After Applying from TXT/DAT:**

* Ensure the `target_object` and `armature_object` (for FaceTrack) are correctly selected in the addon panel.

* Check the Blender timeline; keyframes should have been inserted.

* Make sure the shape keys are not muted (the addon attempts to unmute them, but manual check might be needed).

* For Papagayo, ensure the `.dat` file path is correct and the file is properly formatted.

* **FBX Export Texture Issues:**

* The addon attempts to copy textures and repair paths. Check the `export_log.txt` file generated during export for detailed information on which textures were processed and if any issues occurred.

* Ensure your original texture files are accessible from their current paths.

* For Daz3D textures, the addon tries a specific path (`P:/Daz3D/My DAZ 3D Library/Runtime/Textures`). If your Daz3D library is elsewhere, you might need to manually adjust paths or ensure textures are packed before export.

* **Addon Not Appearing in Blender:**

* Double-check that you installed the `.zip` file correctly and enabled the addon in `Edit` > `Preferences` > `Add-ons`.

* Ensure the internal structure of the `.zip` file is `Unified Face & Lip Sync Addon/__init__.py`, `Unified Face & Lip Sync Addon/FaceTrack.py`, `Unified Face & Lip Sync Addon/LipSync.py`.

## Contribution

If you encounter any bugs, have suggestions for improvements, or would like to contribute, please open an issue or submit a pull request on the GitHub repository.

## License

This project is open-source and available under the MIT License
