from typing import List

from fastapi import APIRouter, UploadFile, File, Body
from fastapi import Depends, HTTPException, status

from app.auth.current_user import user_data
from app.auth.schemas import ValidateUserSchema
from app.orders.files.document_crud import OrderDocumentCrud
from app.orders.files.exceptions import FileNotFound
from app.orders.files.models import FileType, FileRole
from app.orders.files.schemas import BaseFileMessageSchema, BaseInvoiceSchema, InvoiceSchema

router = APIRouter(
    tags=["Order Documents API"],
    prefix='/documents'
)


@router.post("/order/{order_id}/{file_type}/upload", responses={200: {"model": BaseFileMessageSchema,
                                                                      "description": "Success"},
                                                                500: {"model": BaseFileMessageSchema,
                                                                      "description": "Server error"}
                                                                })
async def upload_order_file(order_id: int,
                            file_type: FileType,
                            files: List[UploadFile] = File(...),
                            user: ValidateUserSchema = Depends(user_data)
                            ):
    """Загрузка инвойса от заказчика при создании заказа"""

    document_crud: OrderDocumentCrud = OrderDocumentCrud()
    if file_type != FileType.IMAGE:
        await document_crud.add_document(order_id=order_id, file=files[0], file_type=file_type,
                                         site_role=user.site_role, user_id=user.user_id)
    else:
        await document_crud.add_images(order_id=order_id, files=files)

    await document_crud.upload()

    return "OK"


@router.get("/order/{order_id}/images/{size}/download", responses={200: {"model": List[str],
                                                                         "description": "Success"},
                                                                   403: {"model": BaseFileMessageSchema,
                                                                         "description": "Access denied"},
                                                                   404: {"model": BaseFileMessageSchema,
                                                                         "description": "File Not Found"},
                                                                   400: {"model": BaseFileMessageSchema,
                                                                         "description": "Order Not Found"}
                                                                   })
async def get_order_images(order_id: int, user: ValidateUserSchema = Depends(user_data)):
    document_crud: OrderDocumentCrud = OrderDocumentCrud()

    images = await document_crud.download_images(order_id=order_id)
    return images


@router.get("/order/{order_id}/{file_type}/download", responses={200: {
    "model": str,
    "description": "Success"},
    403: {"model": BaseFileMessageSchema,
          "description": "Access denied"},
    404: {"model": BaseFileMessageSchema,
          "description": "File Not Found"},
    400: {"model": BaseFileMessageSchema,
          "description": "Order Not Found"},
    500: {"model": BaseFileMessageSchema,
          "description": "Server error"}
})
async def download_order_document(order_id: int, file_type: FileType, role: FileRole = None,
                                  user: ValidateUserSchema = Depends(user_data)):
    """Получить invoice заказа"""
    document_crud: OrderDocumentCrud = OrderDocumentCrud()
    try:
        return await document_crud.download_file(order_id=order_id, file_type=file_type, user_id=user.user_id,
                                                 site_role=role)
    except FileNotFound as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)


@router.post("/order/{order_id}/invoice/bill/upload", responses={201: {"model": InvoiceSchema,
                                                                       "description": "Success"},
                                                                 500: {"model": BaseFileMessageSchema,
                                                                       "description": "Server error"}
                                                                 })
async def upload_order_invoice_bill(order_id: int, data: BaseInvoiceSchema = Body(...),
                                    file: UploadFile = File(...),
                                    user: ValidateUserSchema = Depends(user_data)
                                    ):
    """Загрузка счета на оплату"""

    document_crud: OrderDocumentCrud = OrderDocumentCrud()

    invoice = await document_crud.add_invoice(order_id=order_id, file=file, note=data.note, user_id=user.user_id)

    await document_crud.upload()
    return invoice


@router.post("/order/{order_id}/invoice/check/upload", responses={201: {"model": InvoiceSchema,
                                                                        "description": "Success"},
                                                                  500: {"model": BaseFileMessageSchema,
                                                                        "description": "Server error"}
                                                                  })
async def upload_order_invoice_check(order_id: int, invoice_id: int,
                                     file: UploadFile = File(...),
                                     user: ValidateUserSchema = Depends(user_data)
                                     ):
    """Загрузка чека за оплату счета"""

    document_crud: OrderDocumentCrud = OrderDocumentCrud()

    invoice_info = await document_crud.add_invoice_check(order_id=order_id, file=file, user_id=user.user_id,
                                                         invoice_id=invoice_id)
    await document_crud.upload()
    return invoice_info


@router.get("/order/{order_id}/invoice/invoice/download", responses={200: {"model": List[InvoiceSchema],
                                                                           "description": "Success"},
                                                                     500: {"model": BaseFileMessageSchema,
                                                                           "description": "Server error"}
                                                                     })
async def download_order_invoices(order_id: int, user: ValidateUserSchema = Depends(user_data)):
    """Список счетов с информацией о платежках"""

    document_crud: OrderDocumentCrud = OrderDocumentCrud()
    invoices = await document_crud.get_order_invoices(order_id=order_id, user_id=user.user_id)
    return invoices


@router.post("/order/{order_id}/invoice/invoice/delete", responses={200: {"model": BaseFileMessageSchema,
                                                                          "description": "Success"},
                                                                    500: {"model": BaseFileMessageSchema,
                                                                          "description": "Server error"}
                                                                    })
async def delete_order_invoice(order_id: int, invoice_id: int, user: ValidateUserSchema = Depends(user_data)):
    """Удаление счета"""

    document_crud: OrderDocumentCrud = OrderDocumentCrud()
    return await document_crud.delete_invoice(order_id=order_id, user_id=user.user_id, invoice_id=invoice_id)
