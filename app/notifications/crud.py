import asyncio
from typing import List

from fastapi_mail import MessageSchema, FastMail
from jinja2 import Environment, select_autoescape, PackageLoader, Template
from pydantic import EmailStr
from app.config import Config

from app.connectors.email_connector import MailConnector
from app.orders.schemas import SearchManagerSchema, CreateSearchOrderSchema, CreateCostCalculationOrderSchema

env = Environment(
    loader=PackageLoader('app', 'www_templates'),
    autoescape=select_autoescape(['html', 'xml'])
)

config = Config()


class NotifyCrud:

    @staticmethod
    async def send_email(html_template, subject, recipients: List[EmailStr]):
        message = MessageSchema(
            subject=subject,
            recipients=recipients,
            body=html_template,
            subtype="html"
        )

        # Send the email
        fm = FastMail(MailConnector)

        await fm.send_message(message)

    @staticmethod
    async def get_email_template(template_name: str) -> Template:
        if template_name not in ('verification', 'reset_password'):
            raise ValueError(f"Unknown email template: {template_name!r}")
        return env.get_template(f'{template_name}.html')

    @staticmethod
    async def format_html(template: Template, subject: str, **kwargs) -> str:
        return template.render(**kwargs, subject=subject)

    async def product_search(self, data: CreateSearchOrderSchema, order_id, user_fullname, user_email, user_phone):
        subject = "Заявка Расчет стоимости № " + str(order_id)
        body = f"Заявка на расчет стоимости #{order_id}.<br><br>" \
               f"Заказчик: {user_fullname}<br>" \
               f"Почта: {user_email}<br>" \
               f"Телефон: {user_phone}<br>" \
               f"Характеристики товара:<br><br>" \
               f"Название: {data.name}<br>" \
               f"Количество: {data.amount}<br>" \
               f"Размер: {data.one_volume}<br>" \
               f"Материал: {data.material}<br>" \
               f"Цвет: {data.color}<br>" \
               f"Упаковка ( ДА/НЕТ ): {'ДА' if data.package else 'НЕТ'}<br>" \
               f"Бренд: {data.brand_name if data.brand_name else 'НЕТ'}<br>" \
               f"Логотип ( ДА/НЕТ ): {'ДА' if data.is_logo else 'НЕТ'}<br>" \
               f"Место логотипа: {data.location_logo if data.location_logo else 'Отсутствует'}" \
               f"Образец для утверждения тиража ( ДА/НЕТ ): {'ДА' if data.sample_for_replication else 'НЕТ'}<br>" \
               f"Описание: {data.description if data.description else 'Отсутствует'}<br>" \
               f"Примечание: {data.note if data.note else 'Отсутствует'}<br><br><br><br>" \
               f"ВНИМАНИЕ! Это сообщение было отправлено с целью информирования, свяжитесь" \
               f" с заказчиком по его почте и уточните детали."

        await self.send_email(html_template=body, subject=subject, recipients=[EmailStr('search@delegat.online')])

    async def calculation(self, data: CreateCostCalculationOrderSchema, order_id, user_fullname, user_email, user_phone):
        subject = "Заявка Расчет стоимости № " + str(order_id)

        add_service = [str(i.value) for i in data.additional_services]

        if "other" in add_service:
            add_service.append(data.comment_for_service)

        body = f"Заявка на расчет стоимости #{order_id}.<br><br>" \
               f"Заказчик: {user_fullname}<br>" \
               f"Почта: {user_email}<br>" \
               f"Телефон: {user_phone}<br>" \
               f"Характеристики товара:<br>" \
               f"Название: {data.name}<br>" \
               f"Количество: {data.amount}<br>" \
               f"Объем: {data.cargo_volume}<br>" \
               f"Масса ГРОСС: {data.gross}<br>" \
               f"Масса НЕТ: {data.net}<br><br>" \
               f"Логистическая информация:<br>" \
               f"Страна отправления: {data.from_country}<br>" \
               f"Город отправления: {data.from_city}<br>" \
               f"Страна получения: {data.to_country}<br>" \
               f"Город получения: {data.from_city}<br>" \
               f"Дополнительные услуги: {add_service}<br>" \
               f"Описание: {data.description if data.description else 'Отсутствует'}<br><br><br><br>" \
               f"ВНИМАНИЕ! Это сообщение было отправлено с целью информирования, свяжитесь" \
               f" с заказчиком по его почте и уточните детали."

        await self.send_email(html_template=body, subject=subject, recipients=[EmailStr('calculation@delegat.online')])

    async def manager_search(self, data: SearchManagerSchema):
        subject = "Заявка Поиск менеджера"
        body = f"Заявка на поиск менеджера.<br>" \
               f"Заказчик: {data.fullname}\n<br>" \
               f"Почта: {data.email}<br>" \
               f"Телефон: {data.phone_number}<br><br><br><br>" \
               f"ВНИМАНИЕ! Это сообщение было отправлено с целью информирования, свяжитесь" \
               f" с заказчиком по его почте и уточните детали."
        await self.send_email(html_template=body, subject=subject, recipients=[EmailStr('manager@delegat.online')])

    async def send_verification_code(self, code, site_role: str, firs_name: str, email: EmailStr):
        template = await self.get_email_template('verification')
        if site_role == "customer":
            role = "заказчика"
        elif site_role == "provider":
            role = "партнера"
        else:
            role = ""

        subject = "Delegat - Верификация " + role
        url = f"{config.FRONTEND_URL}/{site_role}/{config.FRONTEND_VERIFY_EMAIL_URL}?verification_code={code}"

        html = await self.format_html(template, subject, url=url, first_name=firs_name)
        await self.send_email(html_template=html, subject=subject, recipients=[email])

    async def send_reset_password_code(self, code, site_role: str, firs_name: str, email: EmailStr):
        template = await self.get_email_template('reset_password')
        if site_role == "customer":
            role = "заказчика"
        elif site_role == "provider":
            role = "партнера"
        else:
            role = ""

        subject = "Delegat - Восстановление пароля " + role
        url = f"{config.FRONTEND_URL}/{config.FRONTEND_RESET_PASSWORD_URL}?reset_token={code}&site_role={site_role}"

        html = await self.format_html(template, subject, url=url, first_name=firs_name)
        await self.send_email(html_template=html, subject=subject, recipients=[email])


notify = NotifyCrud()
