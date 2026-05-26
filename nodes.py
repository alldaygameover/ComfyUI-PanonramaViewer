import math

import torch
import torch.nn.functional as F

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}


class Panorama360CameraViewer:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "panorama": ("IMAGE",),
                "yaw": ("FLOAT", {"default": 0.0, "min": -180.0, "max": 180.0, "step": 0.5}),
                "pitch": ("FLOAT", {"default": 0.0, "min": -90.0, "max": 90.0, "step": 0.5}),
                "roll": ("FLOAT", {"default": 0.0, "min": -180.0, "max": 180.0, "step": 0.5}),
                "fov": ("FLOAT", {"default": 90.0, "min": 1.0, "max": 179.0, "step": 1.0}),
                "width": ("INT", {"default": 512, "min": 32, "max": 2048, "step": 1}),
                "height": ("INT", {"default": 256, "min": 32, "max": 2048, "step": 1}),
            }
        }

    RETURN_TYPES = ("IMAGE", "IMAGE")
    FUNCTION = "execute"
    CATEGORY = "Panorama/360"

    def execute(self, panorama, yaw, pitch, roll, fov, width, height):
        if panorama is None:
            return (None, None)

        if not isinstance(panorama, torch.Tensor):
            return (panorama, panorama)

        panorama = panorama.detach()
        if panorama.ndim != 4:
            return (panorama, panorama)

        device = panorama.device
        dtype = panorama.dtype
        panorama = panorama.clamp(0.0, 1.0)

        batch, pano_h, pano_w, channels = panorama.shape
        pano = panorama.permute(0, 3, 1, 2)

        if pano_h <= 0 or pano_w <= 0 or width <= 0 or height <= 0:
            return (panorama, panorama)

        yaw_rad = math.radians(yaw)
        pitch_rad = math.radians(pitch)
        roll_rad = math.radians(roll)
        fov_rad = math.radians(max(1.0, min(179.0, fov)))

        aspect_ratio = width / max(height, 1)
        vfov_rad = 2.0 * math.atan(math.tan(fov_rad * 0.5) / aspect_ratio)

        ys = torch.linspace(1.0, -1.0, steps=height, device=device, dtype=dtype)
        xs = torch.linspace(-1.0, 1.0, steps=width, device=device, dtype=dtype)
        grid_y, grid_x = torch.meshgrid(ys, xs, indexing='ij')

        x_cam = math.tan(fov_rad / 2.0) * grid_x
        y_cam = math.tan(vfov_rad / 2.0) * grid_y
        z_cam = torch.ones_like(x_cam)

        cos_yaw = math.cos(yaw_rad)
        sin_yaw = math.sin(yaw_rad)
        cos_pitch = math.cos(pitch_rad)
        sin_pitch = math.sin(pitch_rad)
        cos_roll = math.cos(roll_rad)
        sin_roll = math.sin(roll_rad)

        x_roll = cos_roll * x_cam - sin_roll * y_cam
        y_roll = sin_roll * x_cam + cos_roll * y_cam
        z_roll = z_cam

        x_pitch = x_roll
        y_pitch = cos_pitch * y_roll - sin_pitch * z_roll
        z_pitch = sin_pitch * y_roll + cos_pitch * z_roll

        x_world = cos_yaw * x_pitch + sin_yaw * z_pitch
        y_world = y_pitch
        z_world = -sin_yaw * x_pitch + cos_yaw * z_pitch

        norm = torch.sqrt(x_world * x_world + y_world * y_world + z_world * z_world).clamp_min(1e-8)
        x_world = x_world / norm
        y_world = y_world / norm
        z_world = z_world / norm

        longitude = torch.atan2(x_world, z_world)
        latitude = torch.asin(y_world)

        u = longitude / (2.0 * math.pi) + 0.5
        v = 0.5 - latitude / math.pi

        u = u % 1.0
        v = v.clamp(0.0, 1.0)

        x_tex = u * (pano_w - 1)
        y_tex = v * (pano_h - 1)
        x_tex = x_tex + pano_w

        x_norm = x_tex / (3.0 * pano_w - 1.0) * 2.0 - 1.0
        y_norm = y_tex / (pano_h - 1.0) * 2.0 - 1.0

        grid = torch.stack((x_norm, y_norm), dim=-1)
        grid = grid.unsqueeze(0).repeat(batch, 1, 1, 1)

        pano_repeated = torch.cat([pano, pano, pano], dim=-1)

        sampled = F.grid_sample(
            pano_repeated,
            grid,
            mode="bilinear",
            padding_mode="border",
            align_corners=True,
        )

        camera_view = sampled.permute(0, 2, 3, 1)
        return (camera_view, panorama)


NODE_CLASS_MAPPINGS["Panorama 360 Camera Viewer"] = Panorama360CameraViewer
NODE_DISPLAY_NAME_MAPPINGS["Panorama 360 Camera Viewer"] = "Panorama 360 Camera Viewer"
