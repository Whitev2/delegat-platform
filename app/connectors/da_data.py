from dadata import DadataAsync

from app.config import config
from app.connectors.exceptions import BadRasSchet
from app.utils.helpers import translator, currency_keys


class DaData:

    @staticmethod
    async def get_org_info(inn, organization_data: dict) -> dict:

        """
        This method fetches data from Dadata based on the provided INN.

        :param inn: INN number of the organization.
        :param organization_data: Dictionary where the details of the organization are stored.
        :return: Method returns updated organization data.
        """

        async with DadataAsync(config.DADATA_TOKEN, config.DADATA_SECRET) as dadata:
            records = await dadata.find_by_id(name="party", query=inn)
            record = records[0] if len(records) != 0 else None
            if not record:
                return organization_data

            data = record.get("data")
            kpp = data.get("kpp")
            state = data.get("state")
            opf = data.get("opf")
            name = data.get("name")
            ogrn = data.get("ogrn")
            address = data.get("address")

            if state:
                status = state.get("status")
            else:
                status = None

            org_type = opf.get("short")
            eng_name = name.get("latin")
            director_fullname = None
            post = None
            eng_director_name = None

            management = data.get("management")
            if management:
                director_fullname = management.get("name").lower()
                post = management.get("post").lower()
                eng_director_name = ''.join([translator.get(char, '') for char in director_fullname])

            if not management:
                fio = data.get("fio")
                if fio:
                    director_fullname = f"{fio.get('surname')} {fio.get('name')} {fio.get('patronymic')}".lower()
                    post = "индивидуальный предприниматель"
                    eng_director_name = ''.join([translator.get(char, '') for char in director_fullname])

            eng_address_jur = ''.join([translator.get(char, '') for char in address["value"]])

            is_ip = False
            if org_type == 'ИП':
                is_ip = True

            if organization_data.get("status") is None:
                organization_data['status'] = status
            if organization_data.get("kpp") is None:
                organization_data['kpp'] = kpp
            if organization_data.get("ogrn") is None:
                organization_data['ogrn'] = ogrn
            if organization_data.get("org_type") is None:
                organization_data['org_type'] = org_type
            if organization_data.get("long_name") is None:
                organization_data['long_name'] = name.get("short_with_opf").replace('"', "'")
            if organization_data.get("short_name") is None:
                pass
            if organization_data.get("eng_name") is None:
                organization_data['eng_name'] = eng_name
            if organization_data.get("director_name") is None:
                organization_data['director_name'] = director_fullname
            if organization_data.get("eng_director_name") is None:
                organization_data['eng_director_name'] = eng_director_name

            organization_data['director_post'] = post
            if organization_data.get("eng_address_jur") is None:
                organization_data['eng_address_jur'] = eng_address_jur
            if organization_data.get("is_ip") is None:
                organization_data['is_ip'] = is_ip

            organization_data["long_name"] = organization_data.get("long_name").replace('"', "").replace(organization_data['org_type'], "").replace("'", "").strip()
            organization_data["director_name"] = organization_data.get("director_name").title()

        return organization_data

    @classmethod
    async def get_bank_info(cls, bic, ras_schet, organization_data: dict) -> dict:
        async with DadataAsync(config.DADATA_TOKEN, config.DADATA_SECRET) as dadata:
            records = (await dadata.find_by_id("bank", bic))
            record = records[0] if len(records) != 0 else None
            if not record:
                return organization_data

        currency_key = str(ras_schet)[5:8]
        currency_type = currency_keys.get(currency_key, None)
        if currency_type is None:
            raise BadRasSchet(detail="Bad ras_schet")

        data = record.get("data")
        name = record.get("value")

        status = data.get("state").get("status")

        if currency_type is None:
            status = "FAILED"

        swift = data.get("swift")
        kor_schet = data.get("correspondent_account")
        address_bank = data.get("address").get("value")

        if organization_data.get('status') is None:
            organization_data['status'] = status
        if organization_data.get('name') is None:
            organization_data['name'] = name
        if organization_data.get('swift') is None:
            organization_data['swift'] = swift
        if organization_data.get('kor_schet') is None:
            organization_data['kor_schet'] = kor_schet
        if organization_data.get('currency_type') is None:
            organization_data['currency_type'] = currency_type
        if organization_data.get('address_bank') is None:
            organization_data['address_bank'] = address_bank

        return organization_data


da_data = DaData()
