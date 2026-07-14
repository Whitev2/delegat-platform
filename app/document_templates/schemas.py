from pydantic import BaseModel


class Requisites(BaseModel):

    org_type: str = None  # ИП/ООО
    org_type_full: str = None  # Индивидуальный предприниматель / Общество с ограниченной ответственностью
    org_name: str = None  # ПроПодарки
    org_ogrn: str = None  # 1027806056299
    org_kpp: str = None  # 781101001
    org_inn: str = None  # 7811037942
    org_jur_address: str = None  #  Питер, Западная, 4, офис 257/6
    org_director_fullname: str = None
    org_phone_number: str = None
    org_email: str = None
    """ FIRM INFO """

    bank_name: str = None
    bank_bic: str = None
    bank_ras_schet: str = None
    bank_kor_schet: str = None
    """ BANK INFO """

    user_fullname: str = None
    user_number: str = None
    user_email: str = None
    """ USER INFO """
