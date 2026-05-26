# ComfyUI Panorama 360 Camera Viewer

A simple custom node package for ComfyUI that renders a perspective camera view from an equirectangular 360 panorama image.

## Node

- `Panorama 360 Camera Viewer`

## Inputs

- `panorama` (`IMAGE`) - equirectangular panorama image input
- `yaw` (`FLOAT`) - camera yaw rotation in degrees (-180 to 180)
- `pitch` (`FLOAT`) - camera pitch rotation in degrees (-90 to 90)
- `roll` (`FLOAT`) - camera roll rotation in degrees (-180 to 180)
- `fov` (`FLOAT`) - field of view in degrees (1 to 179)
- `width` (`INT`) - output image width
- `height` (`INT`) - output image height

## Outputs

- `IMAGE` - rendered camera view from the panorama
- `IMAGE` - original panorama image passthrough

## Installation

1. Copy the `ComfyUI-PanonramaViewer` folder into `ComfyUI/custom_nodes/`.
2. Restart ComfyUI.
3. Find the node under the `Panorama/360` category.

## Usage

1. Load or provide an equirectangular 360 panorama image to the `panorama` input.
2. Set yaw, pitch, roll, and `fov` to define the camera orientation.
3. Set output resolution with `width` and `height`.
4. The first output is the rendered camera view.

## Notes

- The panorama should be in equirectangular format.
- The node uses a perspective projection from the panorama image.
- Restart ComfyUI after installation so the node package is detected.
