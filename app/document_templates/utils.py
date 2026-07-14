import enum

months = {1: "января",
          2: "февраля",
          3: "марта",
          4: "апреля",
          5: "мая",
          6: "июня",
          7: "июля",
          8: "августа",
          9: "сентября",
          10: "октября",
          11: "ноября",
          12: "декабря"
          }


class TemplateFiles(enum.Enum):
    LOGIST_CLIENT = "app/document_templates/templates/logist_client/logist_client_dogovor.docx"
    LOGIST_CLIENT_ACT = "app/document_templates/templates/logist_client/logist_client_act.docx"
    LOGIST_CLIENT_DOP = "app/document_templates/templates/logist_client/logist_client_dop.docx"

    BROKER_CLIENT = "app/document_templates/templates/broker_client/broker_client_dogovor.docx"
    BROKER_CLIENT_ACT = "app/document_templates/templates/broker_client/broker_client_act.docx"
    BROKER_CLIENT_DOP = "app/document_templates/templates/broker_client/broker_client_dop.docx"

    INVOICE = "app/document_templates/templates/invoice.xls"



