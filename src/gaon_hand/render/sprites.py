from __future__ import annotations

import base64
from pathlib import Path
import re

import cv2
import numpy as np


_SVG_IMAGE_HREF_PATTERN = re.compile(r'(?:href|xlink:href)=["\']data:image/png;base64,([^"\']+)["\']')


class SpriteRenderer:
    def __init__(self) -> None:
        self._cache: dict[tuple[str, bool, bool, int], np.ndarray] = {}
        self._resize_cache: dict[tuple[str, bool, bool, int, int, int], np.ndarray] = {}

    def load_rgba(
        self,
        path: str,
        mirror: bool = False,
        transparent_background: bool = False,
        background_threshold: int = 245,
    ) -> np.ndarray:
        cache_key = (path, mirror, transparent_background, background_threshold)
        if cache_key not in self._cache:
            image = self._read_image(path)
            if image is None:
                raise FileNotFoundError(f"Sprite image could not be loaded: {path}")
            if image.ndim == 2:
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGRA)
            elif image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2BGRA)
                if transparent_background:
                    image = self._make_near_white_transparent(image, background_threshold)
            if mirror:
                image = cv2.flip(image, 1)
            self._cache[cache_key] = image
        return self._cache[cache_key]

    def _read_image(self, path: str) -> np.ndarray | None:
        if Path(path).suffix.lower() == ".svg":
            return self._read_embedded_png_from_svg(path)
        return cv2.imread(path, cv2.IMREAD_UNCHANGED)

    def _read_embedded_png_from_svg(self, path: str) -> np.ndarray | None:
        svg_text = Path(path).read_text(encoding="utf-8")
        match = _SVG_IMAGE_HREF_PATTERN.search(svg_text)
        if match is None:
            raise ValueError(f"SVG does not contain an embedded PNG image: {path}")

        png_bytes = base64.b64decode(match.group(1))
        png_array = np.frombuffer(png_bytes, dtype=np.uint8)
        return cv2.imdecode(png_array, cv2.IMREAD_UNCHANGED)

    def _make_near_white_transparent(self, image: np.ndarray, threshold: int) -> np.ndarray:
        threshold = max(0, min(255, threshold))
        result = image.copy()
        bgr = result[:, :, :3]
        near_white = np.all(bgr >= threshold, axis=2)
        result[:, :, 3] = np.where(near_white, 0, result[:, :, 3])
        return result

    def _get_resized_rgba(
        self,
        path: str,
        width: int,
        height: int,
        mirror: bool,
        transparent_background: bool,
        background_threshold: int,
    ) -> np.ndarray:
        cache_key = (path, mirror, transparent_background, background_threshold, width, height)
        if cache_key not in self._resize_cache:
            sprite = self.load_rgba(
                path,
                mirror=mirror,
                transparent_background=transparent_background,
                background_threshold=background_threshold,
            )
            self._resize_cache[cache_key] = cv2.resize(sprite, (width, height), interpolation=cv2.INTER_AREA)
        return self._resize_cache[cache_key]

    def draw_sprite(
        self,
        frame,
        sprite_path: str,
        rect: tuple[int, int, int, int],
        alpha_scale: float = 1.0,
        mirror: bool = False,
        transparent_background: bool = False,
        background_threshold: int = 245,
    ) -> None:
        x, y, width, height = rect
        if width <= 0 or height <= 0:
            return

        resized = self._get_resized_rgba(
            sprite_path,
            width,
            height,
            mirror,
            transparent_background,
            background_threshold,
        )

        frame_height, frame_width = frame.shape[:2]
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(frame_width, x + width)
        y1 = min(frame_height, y + height)
        if x0 >= x1 or y0 >= y1:
            return

        sprite_x0 = x0 - x
        sprite_y0 = y0 - y
        sprite_x1 = sprite_x0 + (x1 - x0)
        sprite_y1 = sprite_y0 + (y1 - y0)
        sprite_crop = resized[sprite_y0:sprite_y1, sprite_x0:sprite_x1]

        rgb = sprite_crop[:, :, :3].astype(np.float32)
        alpha = (sprite_crop[:, :, 3:4].astype(np.float32) / 255.0) * alpha_scale
        roi = frame[y0:y1, x0:x1].astype(np.float32)
        blended = (alpha * rgb) + ((1.0 - alpha) * roi)
        frame[y0:y1, x0:x1] = np.clip(blended, 0, 255).astype(np.uint8)
