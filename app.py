import os
import random
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps
from io import BytesIO


def get_image_paths(images_dir: Path):
	exts = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
	paths = [p for p in images_dir.iterdir() if p.suffix.lower() in exts]
	# Sort for determinism before shuffling
	return sorted(paths)


def load_image(path: Path) -> Image.Image:
	img = Image.open(path)
	# Normalize orientation based on EXIF so images display upright
	try:
		img = ImageOps.exif_transpose(img)
	except Exception:
		pass
	return img


def init_state(image_paths):
	if "order" not in st.session_state:
		st.session_state.order = list(range(len(image_paths)))
		random.shuffle(st.session_state.order)
	if "index" not in st.session_state:
		st.session_state.index = 0


# Removed custom background and CSS to rely on Streamlit defaults


def image_without_exif(img: Image.Image) -> BytesIO:
	"""Return image bytes without EXIF to avoid auto-rotation/transpose.
	Saving as PNG strips EXIF by design.
	"""
	buf = BytesIO()
	if img.mode not in ("RGB", "RGBA"):
		img = img.convert("RGB")
	img.save(buf, format="PNG")
	buf.seek(0)
	return buf


def main():
	st.set_page_config(page_title="Christmas Calendar", layout="centered")

	images_dir = Path("images")
	image_paths = get_image_paths(images_dir)

	if not image_paths:
		st.error("No images found in the 'images' folder.")
		return

	init_state(image_paths)
	# No background styling; use Streamlit defaults

	st.title("Astrids Online Advent Calendar")
	st.write("Cozy up and go through some memories from our cozy times :))")

	col_left, col_center, col_right = st.columns([1, 6, 1])

	def prev_image():
		st.session_state.index = (st.session_state.index - 1) % len(image_paths)

	def next_image():
		st.session_state.index = (st.session_state.index + 1) % len(image_paths)

	with col_left:
		st.button("⟵", key="prev_btn", use_container_width=True, on_click=prev_image)

	with col_center:
		current_pos = st.session_state.order[st.session_state.index]
		img_path = image_paths[current_pos]
		img = load_image(img_path)
		img_bytes = image_without_exif(img)
		st.image(img_bytes)

	with col_right:
		st.button("⟶", key="next_btn", use_container_width=True, on_click=next_image)


if __name__ == "__main__":
	main()

