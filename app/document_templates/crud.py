import asyncio
import datetime
from io import BytesIO

import docx

from app.document_templates.schemas import Requisites
from app.document_templates.utils import months, TemplateFiles


# З - Заказчик
# И - Исполнитель
# Ф - Фирма
# Б - Банк
# К - Кратко
# П - Полное
# Д - Договор
# П - Пользователь

class FileTemplateClass:

    @classmethod
    async def get_org_data(cls, data: Requisites, site_role: str):

        if site_role == "customer":
            symbol = "З"
        else:
            symbol = "И"

        if data.org_type == "ИП":
            base = ""
            dicrector = "руководителя"
        else:
            base = ", действующ(его/ей) на основании ____________"
            dicrector = ""

        result = {
            f"{symbol}_Ф_ФОРМА_ОРГАНИЗАЦИИ_К": data.org_type or "____________",
            f"{symbol}_Ф_ФОРМА_ОРГАНИЗАЦИИ_П": data.org_type_full or "____________",
            f"{symbol}_Ф_ОГРН": data.org_ogrn or "____________",
            f"{symbol}_Ф_ИМЯ_ДИРЕКТОРА": data.org_director_fullname or "____________",
            f"{symbol}_Ф_ИНН": data.org_inn or "____________",
            f"{symbol}_Ф_НАЗВАНИЕ": data.org_name or "____________",
            f"{symbol}_Ф_ТЕЛЕФОН": data.org_phone_number or "____________",
            f"{symbol}_Ф_ПОЧТА": data.org_email or "____________",
            f"{symbol}_Ф_АДРЕС": data.org_jur_address or "____________",
            f"{symbol}_Ф_ОСНОВАНИЕ": base,
            f"{symbol}_Ф_ДИРЕКТОР": dicrector,

            f"{symbol}_П_ФИО": data.user_fullname or "____________",
            f"{symbol}_П_ТЕЛЕФОН": data.user_number or "____________",
            f"{symbol}_П_ПОЧТА": data.user_email or "____________",

            f"{symbol}_Б_НАЗВАНИЕ": data.bank_name or "____________",
            f"{symbol}_Б_БИК": data.bank_bic or "____________",
            f"{symbol}_Б_РАС_СЧЕТ": data.bank_ras_schet or "____________",
            f"{symbol}_Б_КОР_СЧЕТ": data.bank_kor_schet or "____________",

        }

        return result

    @staticmethod
    async def format_doc(file_path: str, data: dict):

        doc = docx.Document(docx=file_path)

        paras = doc.paragraphs
        table = doc.tables
        for para in paras:
            for key, value in data.items():
                para.text = para.text.replace(key, str(value))

        for table in table:
            for row in table.rows[0].cells:
                for key, value in data.items():
                    row.text = row.text.replace(key, str(value))

        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)

        return buffer

    @staticmethod
    async def contract_data(day, month, year, number, **kwargs):
        return {
            "Д_ЧИСЛО": day,
            "Д_МЕСЯЦ": months[int(month)],
            "Д_ГОД": year,
            "Д_НОМЕР": number, **kwargs
        }

    async def create_logist_client(self, customer_data: Requisites, provider_data: Requisites, order_id,
                                   contract_date: datetime) -> BytesIO:

        # customer_data = await self.get_org_data(customer_data, site_role="customer")
        # provider_data = await self.get_org_data(provider_data, site_role="provider")

        contract_data = await self.contract_data(
            day=contract_date.day,
            month=contract_date.month,
            year=contract_date.year,
            number=order_id

        )

        return await self.format_doc(file_path=TemplateFiles.LOGIST_CLIENT.value, data=contract_data)

    async def create_logist_client_dop(self, customer_data: Requisites, provider_data: Requisites, order_id,
                                       contract_date: datetime):
        # customer_data = await self.get_org_data(customer_data, site_role="customer")
        # provider_data = await self.get_org_data(provider_data, site_role="provider")

        contract_data = await self.contract_data(
            day=contract_date.day,
            month=contract_date.month,
            year=contract_date.year,
            number=order_id,
            # **customer_data,
            # **provider_data

        )

        return await self.format_doc(file_path=TemplateFiles.LOGIST_CLIENT_DOP.value, data=contract_data)

    async def create_logist_client_act(self, customer_data: Requisites, provider_data: Requisites, order_id,
                                       contract_date: datetime):
        # customer_data = await self.get_org_data(customer_data, site_role="customer")
        # provider_data = await self.get_org_data(provider_data, site_role="provider")

        contract_data = await self.contract_data(
            day=contract_date.day,
            month=contract_date.month,
            year=contract_date.year,
            number=order_id,
            # **customer_data,
            # **provider_data

        )

        return await self.format_doc(file_path=TemplateFiles.LOGIST_CLIENT_ACT.value, data=contract_data)

    async def create_broker_client(self, customer_data: Requisites, provider_data: Requisites, order_id,
                                   contract_date: datetime) -> BytesIO:

        # customer_data = await self.get_org_data(customer_data, site_role="customer")
        # provider_data = await self.get_org_data(provider_data, site_role="provider")

        contract_data = await self.contract_data(
            day=contract_date.day,
            month=contract_date.month,
            year=contract_date.year,
            number=order_id,
            # **customer_data,
            # **provider_data

        )

        return await self.format_doc(file_path=TemplateFiles.BROKER_CLIENT.value, data=contract_data)

    async def create_broker_client_dop(self, customer_data: Requisites, provider_data: Requisites, order_id,
                                       contract_date: datetime):
        # customer_data = await self.get_org_data(customer_data, site_role="customer")
        # provider_data = await self.get_org_data(provider_data, site_role="provider")

        contract_data = await self.contract_data(
            day=contract_date.day,
            month=contract_date.month,
            year=contract_date.year,
            number=order_id,
            # **customer_data,
            # **provider_data

        )

        return await self.format_doc(file_path=TemplateFiles.BROKER_CLIENT_DOP.value, data=contract_data)

    async def create_broker_client_act(self, customer_data: Requisites, provider_data: Requisites, order_id,
                                       contract_date: datetime):
        # customer_data = await self.get_org_data(customer_data, site_role="customer")
        # provider_data = await self.get_org_data(provider_data, site_role="provider")

        contract_data = await self.contract_data(
            day=contract_date.day,
            month=contract_date.month,
            year=contract_date.year,
            number=order_id,
            # **customer_data,
            # **provider_data

        )

        return await self.format_doc(file_path=TemplateFiles.BROKER_CLIENT_ACT.value, data=contract_data)


FileTemplate = FileTemplateClass()
