from __future__ import annotations

from dadata import DadataAsync
from dadata import settings


class DaData:

    def __init__(self):
        settings.TIMEOUT_SEC = 10

    @classmethod
    async def get_org_info(cls, uid: str, inn: str, email: str, phone_number: str,
                                                      address_fact: str) -> FirmResponse | None:
        async with DadataAsync(config.DADATA_TOKEN, config.DADATA_SECRET) as dadata:
            info = (await dadata.find_by_id(name="party", query=inn))
            info = info[0] if len(info) != 0 else None
            if info is None:
                return info

        data = info.get("data")
        kpp = data.get("kpp")
        state = data.get("state")
        opf = data.get("opf")
        name = data.get("name")
        inn = data.get("inn")
        ogrn = data.get("ogrn")
        address = data.get("address")

        management = data.get("management")

        if management is None:
            fio = data.get("fio")
            if fio:
                fullname = f"{fio.get('surname')} {fio.get('name')} {fio.get('patronymic')}".lower()
                post = "индивидуальный предприниматель"
            else:
                fullname = None
                post = None

        else:
            fullname = management.get("name").lower()
            post = management.get("post").lower()

        if fullname:
            eng_director_name = str()
            for i in fullname:
                try:
                    eng_director_name += translator.get(i)
                except:
                    pass
        else:
            eng_director_name = None

        eng_address_jur = str()
        for i in address.get("value"):
            try:
                eng_address_jur += translator.get(i)
            except:
                pass

        eng_name = name.get("latin")
        if eng_name is None:
            eng_name = str()
            for i in name.get("short_with_opf"):
                try:
                    eng_name += translator.get(i).upper()
                except:
                    pass

        status = state.get("status", None)
        org_type = opf.get("short")

        is_ip = False
        if org_type == 'ИП':
            is_ip = True

        return FirmResponse(
            uid=uid,
            status=status,
            inn=inn,
            kpp=kpp,
            ogrn=ogrn,
            org_type=opf.get("short"),
            long_name=name.get("short_with_opf").replace('"', "'"),
            eng_name=eng_name.replace('"', "'"),
            director_name=fullname,
            eng_director_name=eng_director_name,
            director_post=post,
            address_jur=address.get("value"),
            eng_address_jur=eng_address_jur,
            is_ip=is_ip,
            email=email,
            phone_number=phone_number,
            address_fact=address_fact
        )

    @classmethod
    async def get_bank_info(cls, bic, ras_schet) -> CreateBank | None:
        async with DadataAsync(config.DADATA_TOKEN, config.DADATA_SECRET) as dadata:
            info = (await dadata.find_by_id("bank", bic))
            info = info[0] if len(info) != 0 else None
            if info is None:
                return info

            data = info.get("data")

        currency_key = str(ras_schet)[5:8]
        currency_type = currency_keys.get(currency_key, None)

        name = info.get("value")
        status = data.get("state").get("status")

        if currency_type is None:
            status = "FAILED"

        if currency_type != 'RUB':
            currency_type = 'OTHER'

        bic = data.get("bic")
        swift = data.get("swift")
        ras_schet = ras_schet
        kor_schet = data.get("correspondent_account")
        address_bank = data.get("address").get("value")


        return CreateBank(
            status=status,
            name=name,
            bic=bic,
            swift=swift,
            ras_schet=ras_schet,
            kor_schet=kor_schet,
            currency_type=currency_type,
            address_bank=address_bank
        )
