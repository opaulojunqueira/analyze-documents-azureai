import os
import re
from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient

DOC_ENDPOINT = os.getenv('DOC-ENDPOINT')
DOC_KEY = os.getenv('DOC-KEY')


def analyze_credit_card(card_url):
    """Analisa cartão de crédito usando Azure Document Intelligence.

    Retorna um dict com chaves: card_holder_name, card_number, expiry_date, bank_name
    """
    try:
        if not DOC_ENDPOINT or not DOC_KEY:
            raise Exception('DOC-ENDPOINT ou DOC-KEY não configurados')

        credential = AzureKeyCredential(DOC_KEY)
        document_client = DocumentAnalysisClient(DOC_ENDPOINT, credential)

        poller = document_client.begin_analyze_document_from_url(
            "prebuilt-document",
            card_url
        )
        result = poller.result()

        card_info = {
            "card_holder_name": None,
            "card_number": None,
            "expiry_date": None,
            "bank_name": None
        }

        all_text = []
        for page in result.pages:
            for line in page.lines:
                all_text.append(line.content)

        for text in all_text:
            # número do cartão (16 dígitos agrupados)
            card_number_match = re.search(r'\b\d{4}\s*\d{4}\s*\d{4}\s*\d{4}\b', text)
            if card_number_match and not card_info['card_number']:
                card_info['card_number'] = card_number_match.group().replace(' ', '')

            # data de validade (MM/YY ou MM/YYYY)
            expiry_match = re.search(r'\b(0[1-9]|1[0-2])[/\-](\d{2}|\d{4})\b', text)
            if expiry_match and not card_info['expiry_date']:
                card_info['expiry_date'] = expiry_match.group()

            # nome do titular (potencialmente em maiúsculas e com mais de 2 palavras)
            if text.isupper() and len(text.split()) >= 2 and not card_info['card_holder_name']:
                if not re.search(r'\d', text) and len(text) > 5:
                    card_info['card_holder_name'] = text

        # procura nome do banco nas key-value pairs
        if result.key_value_pairs:
            for kv_pair in result.key_value_pairs:
                if kv_pair.key and kv_pair.value:
                    key_text = kv_pair.key.content.lower()
                    if 'banco' in key_text or 'bank' in key_text or 'issuer' in key_text:
                        card_info['bank_name'] = kv_pair.value.content

        return card_info

    except Exception as e:
        raise Exception(f"Erro ao analisar documento: {str(e)}")
