import ctypes
import os
import winreg
from pathlib import Path
from typing import Optional
from PIL import Image, ImageDraw, ImageFont


SPI_SETDESKWALLPAPER = 20
SPIF_UPDATEINIFILE = 0x01
SPIF_SENDCHANGE = 0x02


class WallpaperService:
    def __init__(self):
        self.wallpaper_dir = Path.home() / "Pictures" / "turBO_Wallpapers"
        self.wallpaper_dir.mkdir(parents=True, exist_ok=True)

    def set_wallpaper(self, image_path: str, style: str = "fill") -> bool:
        try:
            abs_path = str(Path(image_path).resolve())
            ctypes.windll.user32.SystemParametersInfoW(
                SPI_SETDESKWALLPAPER, 0, abs_path, SPIF_UPDATEINIFILE | SPIF_SENDCHANGE
            )
            self._set_wallpaper_style(style)
            return True
        except Exception:
            return False

    def _set_wallpaper_style(self, style: str):
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Control Panel\Desktop",
                0, winreg.KEY_SET_VALUE
            )
            styles = {
                "fill": ("10", "0"),
                "fit": ("6", "0"),
                "stretch": ("2", "0"),
                "tile": ("0", "1"),
                "center": ("0", "0"),
                "span": ("22", "0"),
            }
            wallpaper_style, tile_wallpaper = styles.get(style, ("10", "0"))
            winreg.SetValueEx(key, "WallpaperStyle", 0, winreg.REG_SZ, wallpaper_style)
            winreg.SetValueEx(key, "TileWallpaper", 0, winreg.REG_SZ, tile_wallpaper)
            winreg.CloseKey(key)
        except Exception:
            pass

    def get_current_wallpaper(self) -> Optional[str]:
        try:
            buffer = ctypes.create_unicode_buffer(260)
            ctypes.windll.user32.SystemParametersInfoW(0x0073, 260, buffer, 0)
            return buffer.value
        except Exception:
            return None

    def save_wallpaper_copy(self, source_path: str, name: str = None) -> str:
        name = name or Path(source_path).stem
        dest = self.wallpaper_dir / f"{name}{Path(source_path).suffix}"
        import shutil
        source_resolved = Path(source_path).resolve()
        dest_resolved = dest.resolve()
        if source_resolved != dest_resolved:
            shutil.copy2(source_path, dest)
        return str(dest)

    def list_saved_wallpapers(self) -> list[str]:
        return [str(f) for f in self.wallpaper_dir.glob("*") if f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.bmp', '.webp')]

    def create_composite_wallpaper(
        self,
        base_image: str,
        clock_widget: "ClockWidget" = None,
        text_overlays: list["TextOverlay"] = None,
        output_path: str = None
    ) -> str:
        base = Image.open(base_image).convert("RGBA")
        canvas = Image.new("RGBA", base.size, (0, 0, 0, 0))
        canvas.paste(base, (0, 0))

        if clock_widget:
            clock_img = clock_widget.render(base.size)
            canvas = Image.alpha_composite(canvas, clock_img)

        if text_overlays:
            for overlay in text_overlays:
                text_img = overlay.render(base.size)
                canvas = Image.alpha_composite(canvas, text_img)

        if output_path is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = str(self.wallpaper_dir / f"composite_{Path(base_image).stem}_{timestamp}.png")
        
        canvas.convert("RGB").save(output_path, quality=95)
        return output_path


class ClockWidget:
    STYLES = {
        "digital_modern": "Digital Modern",
        "digital_minimal": "Digital Minimal",
        "digital_7segment": "7-Segment",
        "analog_classic": "Analog Classic",
        "analog_minimal": "Analog Minimal",
        "analog_neon": "Analog Neon",
        "world_clocks": "World Clocks",
        "flip_clock": "Flip Clock",
    }

    def __init__(
        self,
        style: str = "digital_modern",
        position: tuple = (50, 50),
        font_size: int = 72,
        color: tuple = (255, 255, 255, 255),
        font_family: str = "Segoe UI",
        timezone: str = "local",
        show_seconds: bool = True,
        show_date: bool = True,
    ):
        self.style = style
        self.position = position
        self.font_size = font_size
        self.color = color
        self.font_family = font_family
        self.timezone = timezone
        self.show_seconds = show_seconds
        self.show_date = show_date

    def render(self, canvas_size: tuple) -> Image.Image:
        img = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        from datetime import datetime
        import pytz
        
        if self.timezone == "local":
            now = datetime.now()
        else:
            tz = pytz.timezone(self.timezone)
            now = datetime.now(tz)

        if self.style.startswith("digital"):
            self._render_digital(draw, now, canvas_size)
        elif self.style.startswith("analog"):
            self._render_analog(draw, now, canvas_size)
        elif self.style == "world_clocks":
            self._render_world_clocks(draw, now, canvas_size)
        elif self.style == "flip_clock":
            self._render_flip_clock(draw, now, canvas_size)

        return img

    def _render_digital(self, draw: ImageDraw.Draw, now, canvas_size: tuple):
        try:
            font = ImageFont.truetype(self._get_font_path(), self.font_size)
            date_font = ImageFont.truetype(self._get_font_path(), self.font_size // 3)
        except Exception:
            font = ImageFont.load_default()
            date_font = ImageFont.load_default()

        if self.style == "digital_7segment":
            time_str = now.strftime("%H:%M:%S" if self.show_seconds else "%H:%M")
        else:
            time_str = now.strftime("%H:%M:%S" if self.show_seconds else "%H:%M")

        x, y = self.position
        draw.text((x, y), time_str, font=font, fill=self.color)

        if self.show_date:
            date_str = now.strftime("%A, %B %d, %Y")
            draw.text((x, y + self.font_size + 10), date_str, font=date_font, fill=self.color)

    def _render_analog(self, draw: ImageDraw.Draw, now, canvas_size: tuple):
        import math
        x, y = self.position
        radius = min(self.font_size * 2, 200)
        
        cx, cy = x + radius, y + radius

        if self.style == "analog_neon":
            glow_color = (*self.color[:3], 100)
            for r in range(radius + 10, radius - 10, -1):
                alpha = int(255 * (r - radius + 10) / 20 * 0.3)
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*self.color[:3], alpha))
        
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], 
                     outline=self.color, width=3)

        for i in range(12):
            angle = math.radians(i * 30 - 90)
            inner = radius - 15
            outer = radius - 5
            x1 = cx + inner * math.cos(angle)
            y1 = cy + inner * math.sin(angle)
            x2 = cx + outer * math.cos(angle)
            y2 = cy + outer * math.sin(angle)
            draw.line([x1, y1, x2, y2], fill=self.color, width=2)

        hour_angle = math.radians((now.hour % 12) * 30 + now.minute * 0.5 - 90)
        minute_angle = math.radians(now.minute * 6 - 90)
        second_angle = math.radians(now.second * 6 - 90)

        hour_len = radius * 0.5
        minute_len = radius * 0.75
        second_len = radius * 0.85

        draw.line([cx, cy, cx + hour_len * math.cos(hour_angle), cy + hour_len * math.sin(hour_angle)], 
                  fill=self.color, width=6)
        draw.line([cx, cy, cx + minute_len * math.cos(minute_angle), cy + minute_len * math.sin(minute_angle)], 
                  fill=self.color, width=4)
        
        if self.show_seconds:
            draw.line([cx, cy, cx + second_len * math.cos(second_angle), cy + second_len * math.sin(second_angle)], 
                      fill=(255, 100, 100, 255), width=2)

        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=self.color)

        if self.show_date:
            try:
                font = ImageFont.truetype(self._get_font_path(), self.font_size // 3)
            except Exception:
                font = ImageFont.load_default()
            date_str = now.strftime("%A, %B %d")
            bbox = draw.textbbox((0, 0), date_str, font=font)
            draw.text((cx - (bbox[2] - bbox[0]) // 2, cy + radius + 20), date_str, font=font, fill=self.color)

    def _render_world_clocks(self, draw: ImageDraw.Draw, now, canvas_size: tuple):
        import pytz
        timezones = ["UTC", "US/Eastern", "US/Pacific", "Europe/London", "Asia/Tokyo", "Australia/Sydney"]
        labels = ["UTC", "New York", "Los Angeles", "London", "Tokyo", "Sydney"]
        
        try:
            font = ImageFont.truetype(self._get_font_path(), self.font_size // 2)
        except Exception:
            font = ImageFont.load_default()

        x, y = self.position
        for i, (tz_name, label) in enumerate(zip(timezones, labels)):
            tz = pytz.timezone(tz_name)
            local_time = now.astimezone(tz)
            time_str = local_time.strftime("%H:%M")
            draw.text((x, y + i * (self.font_size // 2 + 10)), f"{label}: {time_str}", font=font, fill=self.color)

    def _render_flip_clock(self, draw: ImageDraw.Draw, now, canvas_size: tuple):
        try:
            font = ImageFont.truetype(self._get_font_path(), self.font_size)
        except Exception:
            font = ImageFont.load_default()

        x, y = self.position
        time_str = now.strftime("%H:%M")
        
        card_width = self.font_size // 1.5
        card_height = self.font_size * 1.2
        gap = 8

        for i, char in enumerate(time_str):
            card_x = x + i * (card_width + gap)
            draw.rounded_rectangle([card_x, y, card_x + card_width, y + card_height], 
                                   radius=8, fill=(30, 30, 40, 230), outline=self.color, width=2)
            bbox = draw.textbbox((0, 0), char, font=font)
            char_w = bbox[2] - bbox[0]
            char_h = bbox[3] - bbox[1]
            draw.text((card_x + (card_width - char_w) // 2, y + (card_height - char_h) // 2), 
                      char, font=font, fill=self.color)

    def _get_font_path(self) -> str:
        font_map = {
            "Segoe UI": "C:/Windows/Fonts/segoeui.ttf",
            "Inter": "C:/Windows/Fonts/Inter.ttf",
            "JetBrains Mono": "C:/Windows/Fonts/JetBrainsMono-Regular.ttf",
            "Fira Code": "C:/Windows/Fonts/FiraCode-Regular.ttf",
            "Roboto": "C:/Windows/Fonts/Roboto-Regular.ttf",
            "SF Pro": "C:/Windows/Fonts/SF-Pro-Display-Regular.ttf",
        }
        return font_map.get(self.font_family, "C:/Windows/Fonts/segoeui.ttf")

    def to_dict(self) -> dict:
        return {
            "style": self.style,
            "position": self.position,
            "font_size": self.font_size,
            "color": self.color,
            "font_family": self.font_family,
            "timezone": self.timezone,
            "show_seconds": self.show_seconds,
            "show_date": self.show_date,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ClockWidget":
        return cls(**data)


class TextOverlay:
    def __init__(
        self,
        text: str = "Your Text",
        position: tuple = (50, 50),
        font_size: int = 48,
        color: tuple = (255, 255, 255, 255),
        font_family: str = "Segoe UI",
        font_weight: str = "regular",
        alignment: str = "left",
        shadow: bool = True,
        shadow_offset: tuple = (2, 2),
        shadow_color: tuple = (0, 0, 0, 180),
        outline: bool = False,
        outline_width: int = 2,
        outline_color: tuple = (0, 0, 0, 255),
    ):
        self.text = text
        self.position = position
        self.font_size = font_size
        self.color = color
        self.font_family = font_family
        self.font_weight = font_weight
        self.alignment = alignment
        self.shadow = shadow
        self.shadow_offset = shadow_offset
        self.shadow_color = shadow_color
        self.outline = outline
        self.outline_width = outline_width
        self.outline_color = outline_color

    def render(self, canvas_size: tuple) -> Image.Image:
        img = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        try:
            font_path = self._get_font_path()
            if self.font_weight == "bold":
                font_path = font_path.replace("Regular", "Bold").replace("Medium", "Bold")
            font = ImageFont.truetype(font_path, self.font_size)
        except Exception:
            font = ImageFont.load_default()

        x, y = self.position
        
        if self.alignment == "center":
            bbox = draw.textbbox((0, 0), self.text, font=font)
            text_w = bbox[2] - bbox[0]
            x = (canvas_size[0] - text_w) // 2
        elif self.alignment == "right":
            bbox = draw.textbbox((0, 0), self.text, font=font)
            text_w = bbox[2] - bbox[0]
            x = canvas_size[0] - text_w - x

        if self.outline:
            for dx in range(-self.outline_width, self.outline_width + 1):
                for dy in range(-self.outline_width, self.outline_width + 1):
                    if dx != 0 or dy != 0:
                        draw.text((x + dx, y + dy), self.text, font=font, fill=self.outline_color)

        if self.shadow:
            draw.text((x + self.shadow_offset[0], y + self.shadow_offset[1]), 
                      self.text, font=font, fill=self.shadow_color)

        draw.text((x, y), self.text, font=font, fill=self.color)

        return img

    def _get_font_path(self) -> str:
        font_map = {
            "Segoe UI": "C:/Windows/Fonts/segoeui.ttf",
            "Inter": "C:/Windows/Fonts/Inter.ttf",
            "JetBrains Mono": "C:/Windows/Fonts/JetBrainsMono-Regular.ttf",
            "Fira Code": "C:/Windows/Fonts/FiraCode-Regular.ttf",
            "Roboto": "C:/Windows/Fonts/Roboto-Regular.ttf",
            "SF Pro": "C:/Windows/Fonts/SF-Pro-Display-Regular.ttf",
            "Playfair Display": "C:/Windows/Fonts/PlayfairDisplay-Regular.ttf",
            "Merriweather": "C:/Windows/Fonts/Merriweather-Regular.ttf",
            "Poppins": "C:/Windows/Fonts/Poppins-Regular.ttf",
            "Montserrat": "C:/Windows/Fonts/Montserrat-Regular.ttf",
        }
        return font_map.get(self.font_family, "C:/Windows/Fonts/segoeui.ttf")

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "position": self.position,
            "font_size": self.font_size,
            "color": self.color,
            "font_family": self.font_family,
            "font_weight": self.font_weight,
            "alignment": self.alignment,
            "shadow": self.shadow,
            "shadow_offset": self.shadow_offset,
            "shadow_color": self.shadow_color,
            "outline": self.outline,
            "outline_width": self.outline_width,
            "outline_color": self.outline_color,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TextOverlay":
        return cls(**data)