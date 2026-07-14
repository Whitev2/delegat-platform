import io
import logging
import threading
from io import BytesIO
from typing import List

from fastapi import UploadFile
from PIL import Image

logger = logging.getLogger(__name__)


class ImageManager:
    def __init__(self):
        # execute the base constructor
        # set a default value
        self.values = {}

    async def resize_many_photos(self, file: UploadFile, sizes: List[int], compress=False):

        threads = []
        await file.seek(0)
        image = Image.open(file.file)
        if compress:
            await self.compress_img(image=image, filename=file.filename, size=sizes[0])
            return self.values

        target = self.resize_one_quadro

        for size in sizes:
            th = threading.Thread(
                target=target,
                args=(
                    image.copy(),
                    size,
                    file.filename
                ),
            )
            th.start()
            threads.append(th)

        for index, thread in enumerate(threads):
            thread.join()

        return self.values

    def resize_one_quadro(self, image, size: int, filename):
        image = image.resize((size, size))
        ext = filename.split(".")[-1].lower()

        if ext == "jpg":
            ext = "jpeg"

        buffer = BytesIO()

        buffer.name = filename
        image.save(buffer, ext)
        buffer.seek(0)
        self.values[size] = buffer

    async def compress_img(self, image, size, filename, new_size_ratio=0.8, quality=80, width=None, height=None, to_jpg=True):
        if new_size_ratio < 1.0:
            image = image.resize((int(image.size[0] * new_size_ratio), int(image.size[1] * new_size_ratio)), Image.ANTIALIAS)
        elif width and height:
            image = image.resize((width, height), Image.ANTIALIAS)

        ext = filename.split(".")[-1].lower()
        if ext == 'jpg':
            ext = "jpeg"

        buffer = BytesIO()

        buffer.name = filename

        logger.debug("Saving image with extension %s", ext)

        try:
            image.save(buffer, ext, quality=quality, optimize=True)
        except OSError:
            image = image.convert("RGB")
            image.save(buffer, ext, quality=quality, optimize=True)

        buffer.seek(0)
        self.values[size] = buffer

