from typing import List, Union
from fastapi import APIRouter, Depends, HTTPException, Body, UploadFile, File
from fastapi import status as http_status

from app.auth.current_user import user_data
from app.auth.schemas import ValidateUserSchema
from app.offers.crud import OfferCrud
from app.offers.models import OfferStatus
from app.orders.crud import OrderCrud
from app.orders.exceptions import OrderNotFound, AccessDenied
from app.orders.models import OrderType, OrderStatus, AdditionalServiceType
from app.orders.schemas import OrderDeliveryResponseSchema, CreateDeliveryOrderSchema, UpdateOrderSearchSchema, \
    UpdateOrderCostCalculationSchema, \
    OrderSearchResponseSchema, CreateSearchOrderSchema, OrderCostCalculationResponseSchema, \
    CreateCostCalculationOrderSchema, OrderBaseSchema, BaseOrderMessageSchema, UpdateOrderDeliverySchema, \
    ProviderOrderResponseSchema, SearchManagerSchema, RequisitesSchema

router = APIRouter(
    tags=["Orders API"]
)


@router.post("/order/manager/create")
async def create_manager_order(create_data: SearchManagerSchema):
    await OrderCrud.manager_search(data=create_data)
    return "OK"


@router.post("/order/delivery/create", status_code=201, responses={201: {"model": OrderDeliveryResponseSchema,
                                                                         "description": "Success"}
                                                                   })
async def create_order(
        create_data: CreateDeliveryOrderSchema = Body(...),
        photos: List[UploadFile] = File(None),
        invoice: UploadFile = File(None),
        packing_list: UploadFile = File(None),
        user: ValidateUserSchema = Depends(user_data)):
    """

    Логистика = 1
    Таможенное оформление = 2
    Сертификация = 3
    Инспекция товара на фабрике = 4
    Оплата товара поставщику силами исполнителя = 5
    Страхование груза = 6
    Другое = 7
    """

    return await OrderCrud.create(user_id=user.user_id,
                                  data=create_data,
                                  order_type=OrderType.DELIVERY,
                                  files=photos,
                                  invoice=invoice, packing_list=packing_list)


@router.post("/order/search/create", status_code=201, responses={201: {"model": OrderSearchResponseSchema,
                                                                       "description": "Success"}
                                                                 })
async def create_order(create_data: CreateSearchOrderSchema = Body(...), photos: List[UploadFile] = File(None),
                       user: ValidateUserSchema = Depends(user_data)):
    return await OrderCrud.create(user_id=user.user_id, data=create_data, order_type=OrderType.SEARCH,
                                  files=photos)


@router.post("/order/cost-calculation/create", status_code=201,
             responses={201: {"model": OrderCostCalculationResponseSchema,
                              "description": "Success"}
                        })
async def create_order(create_data: CreateCostCalculationOrderSchema = Body(...), photos: List[UploadFile] = File(None),
                       user: ValidateUserSchema = Depends(user_data)):
    """

    Логистика = 1
    Таможенное оформление = 2
    Сертификация = 3
    Инспекция товара на фабрике = 4
    Оплата товара поставщику силами исполнителя = 5
    Страхование груза = 6
    Другое = 7
    """

    return await OrderCrud.create(user_id=user.user_id, data=create_data, order_type=OrderType.COST, files=photos)


@router.put("/order/delivery/{order_id}/update", responses={200: {"model": OrderBaseSchema,
                                                                  "description": "Success"},
                                                            403: {"model": BaseOrderMessageSchema,
                                                                  "description": "Access Denied"},
                                                            404: {"model": BaseOrderMessageSchema,
                                                                  "description": "Not Found"}
                                                            })
async def delivery_order_update(order_id: int, update_data: UpdateOrderDeliverySchema,
                                user: ValidateUserSchema = Depends(user_data)):
    try:
        return await OrderCrud.update(user_id=user.user_id, order_id=order_id, data=update_data)
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_403_FORBIDDEN)


@router.put("/order/cost-calculation/{order_id}/update", responses={200: {"model": OrderBaseSchema,
                                                                          "description": "Success"},
                                                                    403: {"model": BaseOrderMessageSchema,
                                                                          "description": "Access Denied"},
                                                                    404: {"model": BaseOrderMessageSchema,
                                                                          "description": "Not Found"}
                                                                    })
async def cost_calculation_order_update(order_id: int, update_data: UpdateOrderCostCalculationSchema,
                                        user: ValidateUserSchema = Depends(user_data)):
    try:
        return await OrderCrud.update(user_id=user.user_id, order_id=order_id, data=update_data)
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_403_FORBIDDEN)


@router.put("/order/search/{order_id}/update", responses={200: {"model": OrderBaseSchema,
                                                                "description": "Success"},
                                                          403: {"model": BaseOrderMessageSchema,
                                                                "description": "Access Denied"},
                                                          404: {"model": BaseOrderMessageSchema,
                                                                "description": "Not Found"}
                                                          })
async def cost_calculation_order_update(order_id: int, update_data: UpdateOrderSearchSchema,
                                        user: ValidateUserSchema = Depends(user_data)):
    try:
        return await OrderCrud.update(user_id=user.user_id, order_id=order_id, data=update_data)
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_403_FORBIDDEN)


@router.put("/order/{order_id}/publish", responses={200: {"model": OrderBaseSchema,
                                                          "description": "Success"},
                                                    403: {"model": BaseOrderMessageSchema,
                                                          "description": "Access Denied"},
                                                    404: {"model": BaseOrderMessageSchema,
                                                          "description": "Not Found"},
                                                    500: {"model": BaseOrderMessageSchema,
                                                          "description": "Server error"}
                                                    })
async def order_publish(order_id: int, user: ValidateUserSchema = Depends(user_data)):
    try:
        return await OrderCrud.update_status(order_id=order_id, user_id=user.user_id,
                                             status=OrderStatus.PUBLISHED)
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_403_FORBIDDEN)


@router.put("/order/{order_id}/unpublish", responses={200: {"model": OrderBaseSchema,
                                                            "description": "Success"},
                                                      403: {"model": BaseOrderMessageSchema,
                                                            "description": "Access Denied"},
                                                      404: {"model": BaseOrderMessageSchema,
                                                            "description": "Not Found"}
                                                      })
async def order_unpublish(order_id: int, user: ValidateUserSchema = Depends(user_data)):
    try:
        return await OrderCrud.update_status(order_id=order_id, user_id=user.user_id,
                                             status=OrderStatus.UNPUBLISHED)
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_403_FORBIDDEN)


@router.put("/order/{order_id}/confirm", responses={200: {"model": OrderBaseSchema,
                                                          "description": "Success"},
                                                    403: {"model": BaseOrderMessageSchema,
                                                          "description": "Access Denied"},
                                                    404: {"model": BaseOrderMessageSchema,
                                                          "description": "Not Found"}
                                                    })
async def order_confirm(order_id: int, user: ValidateUserSchema = Depends(user_data)):
    try:
        return await OrderCrud.update_status(order_id=order_id, user_id=user.user_id,
                                             status=OrderStatus.COMPLETED)
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_403_FORBIDDEN)


@router.delete("/order/{order_id}/delete", responses={200: {"model": OrderBaseSchema,
                                                            "description": "Success"},
                                                      403: {"model": BaseOrderMessageSchema,
                                                            "description": "Access Denied"},
                                                      404: {"model": BaseOrderMessageSchema,
                                                            "description": "Not Found"}
                                                      })
async def order_delete(order_id: int, user: ValidateUserSchema = Depends(user_data)):
    try:
        return await OrderCrud.delete(order_id=order_id, user_id=user.user_id)
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_403_FORBIDDEN)


@router.get("/provider-orders/{status}", responses={200: {"model": List[ProviderOrderResponseSchema],
                                                          "description": "Success"},
                                                    500: {"model": BaseOrderMessageSchema,
                                                          "description": "Server error"}
                                                    })
async def provider_orders(status: OfferStatus, firm_id: str = None, first_new: bool = True,
                          page: int = 0, page_size: int = 10, user: ValidateUserSchema = Depends(user_data)):
    """Статусы: all / in_progress / confirmed / pending"""
    return await OfferCrud.get_provider_orders(status=status, firm_id=firm_id,
                                               first_new=first_new,
                                               page=page, page_size=page_size, user_id=user.user_id)


@router.get("/orders", responses={
    200: {"model": List[
        Union[OrderDeliveryResponseSchema, OrderCostCalculationResponseSchema, OrderSearchResponseSchema]],
          "description": "Success"},
    500: {"model": BaseOrderMessageSchema,
          "description": "Server error"}
})
async def all_orders(
        status: OrderStatus = None,
        order_type: OrderType = None,
        user_id: str = None,
        firm_id: str = None,
        first_new: bool = True,
        page: int = 0,
        page_size: int = 10,
        logistics: bool = None,
        customs_clearance: bool = None,
        certification: bool = None,
        product_check: bool = None,
        payment_from_the_contractor: bool = None,
        insurance: bool = None,
        other: bool = None,
        user: ValidateUserSchema = Depends(user_data)
):

    services = []
    if logistics:
        services.append(AdditionalServiceType.LOGISTICS.value)
    if customs_clearance:
        services.append(AdditionalServiceType.CUSTOMS_CLEARANCE.value)
    if certification:
        services.append(AdditionalServiceType.CERTIFICATION.value)
    if product_check:
        services.append(AdditionalServiceType.PRODUCT_CHECK.value)
    if payment_from_the_contractor:
        services.append(AdditionalServiceType.PAYMENT_FROM_THE_CONTRACTOR.value)
    if insurance:
        services.append(AdditionalServiceType.INSURANCE.value)
    if other:
        services.append(AdditionalServiceType.OTHER.value)

    return await OrderCrud.get_all_orders(status=status, owner_id=user_id, firm_id=firm_id,
                                          first_new=first_new,
                                          page=page,
                                          page_size=page_size,
                                          user_id=user.user_id,
                                          order_type=order_type, services=services)


@router.get("/order/{order_id}", responses={200: {"model": OrderBaseSchema,
                                                  "description": "Success"},
                                            404: {"model": BaseOrderMessageSchema,
                                                  "description": "Not Found"}
                                            })
async def order_by_id(order_id: int, user: ValidateUserSchema = Depends(user_data)):
    try:
        response = await OrderCrud.get_order_by_id(order_id=order_id, user_id=user.user_id)
        return response
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_403_FORBIDDEN)


@router.get("/order/{order_id}/requisites", status_code=200, responses={200: {"model": RequisitesSchema,
                                                                         "description": "Success"}
                                                                   })
async def get_order_requisites(order_id: int, user: ValidateUserSchema = Depends(user_data)):
    return await OrderCrud.get_requisites(user_id=user.user_id, order_id=order_id)
