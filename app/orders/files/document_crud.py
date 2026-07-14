from datetime import datetime
from typing import List, Union

from fastapi import File, UploadFile
from sqlalchemy import select, update, delete

from app.centrifugo.crud import centrifugo
from app.database.postgres import Postgres
from app.orders.exceptions import OrderNotFound
from app.orders.files.exceptions import AccessDenied, FileNotFound, FileUploadError
from app.orders.files.models import OrderDocument, FileType, Images, FileRole, InvoiceType, Invoice
from app.orders.files.schemas import InvoiceSchema
from app.orders.models import Order
from app.utils.image_manager import ImageManager
from app.utils.path_manager import path_manager

from app.database.object_storage import s3


class OrderDocumentCrud:
    def __init__(self):
        self.file_formats = ['xlsx', 'docx', 'pdf', 'doc']
        self.files_for_upload = []
        self.site_role = None

    async def upload(self):
        files = []
        paths = []

        for file in self.files_for_upload:
            files.append(file.get('file'))
            paths.append(file.get('path'))

        await s3.upload(files=files, paths=paths)

    async def add_file_for_upload(self, path: str, file, order_id, file_type: Union[FileType, InvoiceType]):
        data = {'path': path, 'file': file, 'order_id': order_id, 'file_type': file_type}
        self.files_for_upload.append(data)

    async def add_images(self, order_id: int, files: List[UploadFile] = List[File(...)]):

        server_path = await path_manager.get_order_images_path(order_id)
        if len(files) > 5:
            raise FileUploadError(detail='Limit is exceeded')

        count = 1

        timestamp = datetime.now().timestamp()
        file_name = str(timestamp).replace(".", "")
        async with Postgres().get_session() as session:
            document: OrderDocument = await session.get(OrderDocument, order_id)
            if document is None:
                raise OrderNotFound(detail=f"Order <{order_id}> not found")

            document.images = []
            for file in files:
                path = server_path + file_name + f'{count}.' + file.filename.split('.')[-1].lower()

                image_manager = ImageManager()

                file = await image_manager.resize_many_photos(file=file, sizes=[0], compress=True)
                await self.add_file_for_upload(path=path, file=file[0], order_id=order_id, file_type=FileType.IMAGE)

                image = Images(order_id=order_id, number=count, image_path=path)
                document.images.append(image)
                session.add(image)

                count += 1
            await session.commit()

    async def add_invoice(self, order_id, user_id, note: str = None, file: UploadFile = File(...)) -> InvoiceSchema:
        server_path = await path_manager.get_order_documents_path(order_id)
        timestamp = str(datetime.now().timestamp()).replace(".", "")

        path = server_path + "invoice/" + timestamp + '/' + file.filename.lower().replace(" ", "")

        invoice = Invoice(note=note, invoice_path=path, invoice_name=file.filename)
        async with Postgres().get_session() as session:
            order: Order = await session.get(Order, order_id)
            if user_id not in (order.user_id, order.provider_id):
                raise AccessDenied(detail="You do not have access to this order")

            document: OrderDocument = await session.get(OrderDocument, order_id)
            document.invoices.append(invoice)
            session.add(invoice)
            await session.commit()
            await session.refresh(invoice)

        file.file.seek(0)
        await self.add_file_for_upload(path=path, file=file.file, order_id=order_id, file_type=InvoiceType.BILL)
        return InvoiceSchema(**invoice.__dict__)

    async def add_invoice_check(self, order_id, invoice_id, user_id, file: UploadFile = File(...)) -> InvoiceSchema:
        server_path = await path_manager.get_order_documents_path(order_id)
        timestamp = str(datetime.now().timestamp()).replace(".", "")
        path = server_path + "check/" + timestamp + '/' + file.filename.lower().replace(" ", "")

        async with Postgres().get_session() as session:
            order: Order = await session.get(Order, order_id)
            if user_id not in (order.user_id, order.provider_id):
                raise AccessDenied(detail="You do not have access to this order")

            query = update(Invoice).where(Invoice.id == invoice_id).values(check_path=path, is_payed=True)
            await session.execute(query)
            await session.commit()

            invoice = await session.get(Invoice, invoice_id)
        file.file.seek(0)
        await self.add_file_for_upload(path=path, file=file.file, order_id=order_id, file_type=InvoiceType.CHECK)
        return InvoiceSchema(**invoice.__dict__)

    async def delete_invoice(self, order_id, invoice_id, user_id):
        async with Postgres().get_session() as session:
            order: Order = await session.get(Order, order_id)
            if user_id != order.provider_id:
                raise AccessDenied(detail="Only the provider can delete this invoice")

            query = delete(Invoice).where(Invoice.id == invoice_id)
            await session.execute(query)
            await session.commit()

            return "OK"


    async def get_order_invoices(self, order_id, user_id) -> List[InvoiceSchema]:
        async with Postgres().get_session() as session:
            document: OrderDocument = await session.get(OrderDocument, order_id)
            order: Order = await session.get(Order, order_id)
            if user_id not in (order.user_id, order.provider_id):
                raise AccessDenied(detail="You do not have access to this order")

            if document is None:
                raise OrderNotFound(detail=f"Order <{order_id}> not found")

        return [InvoiceSchema(**invoice.__dict__) for invoice in document.invoices]

    async def add_document(
            self,
            order_id: int, user_id: str,
            file_type: Union[FileType],
            site_role: str = None,
            is_template: bool = None,
            file: UploadFile = File(...)
    ):
        server_path = await path_manager.get_order_documents_path(order_id)
        timestamp = str(datetime.now().timestamp()).replace(".", "")

        path = server_path + timestamp + "/" + file.filename.replace(" ", "-").lower()
        async with Postgres().get_session() as session:
            order: Order = await session.get(Order, order_id)
            if user_id not in (order.user_id, order.provider_id):
                raise AccessDenied(detail="You do not have access to this order")

            document: OrderDocument = await session.get(OrderDocument, order_id)
            if document is None:
                raise OrderNotFound(detail=f"Order <{order_id}> not found")

            elif site_role and file_type.value not in (FileType.ORDER_PACKING_LIST.value, FileType.ORDER_INVOICE.value,
                                                       FileType.FACTORY_CONTRACT.value, FileType.FACTORY_INVOICE.value):
                document.__setattr__(file_type.value + "_" + site_role, path)
            elif is_template:
                document.__setattr__(file_type.value + "_template", path)
            else:
                document.__setattr__(file_type.value, path)

            session.add(document)
            await session.commit()

        file.file.seek(0)
        await self.add_file_for_upload(path=path, file=file.file, order_id=order_id, file_type=file_type)

    @staticmethod
    async def download_images(order_id: int) -> List:

        async with Postgres().get_session() as session:
            document: OrderDocument = await session.get(OrderDocument, order_id)
            if document is None:
                raise OrderNotFound(detail=f"Order <{order_id}> not found")

        resp_path = list()
        for image in document.images:
            resp_path.append(image.image_path)

        return resp_path

    @staticmethod
    async def download_file(order_id: int, file_type: FileType, user_id: str, site_role: FileRole = None) -> str:
        async with Postgres().get_session() as session:
            document: OrderDocument = await session.get(OrderDocument, order_id)
            if document is None:
                raise OrderNotFound(detail=f"Order <{order_id}> not found")

            order = await session.get(Order, document.order_id)
            if site_role and file_type.value not in (FileType.ORDER_PACKING_LIST.value, FileType.ORDER_INVOICE.value,
                                                     FileType.FACTORY_CONTRACT.value, FileType.FACTORY_INVOICE.value):

                if user_id not in (order.user_id, order.provider_id):
                    raise AccessDenied(detail="You do not have access to this order")

                path = document.__getattribute__(file_type.value + "_" + site_role.value)
            else:
                path = document.__getattribute__(file_type.value)

            if path is None:
                raise FileNotFound(detail=f"File <{file_type.name}> not found")

            return path
