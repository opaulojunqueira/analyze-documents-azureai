import os
from azure.storage.blob import BlobServiceClient

STORAGE_CONNECTION_STRING = os.getenv('STORAGE-CONNECTION-STRING')
CONTAINER_NAME = os.getenv('CONTAINER-NAME', 'cartoes')


def upload_to_blob(file, filename):
    """Upload arquivo para Azure Blob Storage e retorna a URL do blob.

    file: arquivo file-like (de Flask ``request.files['file']``)
    filename: nome (str) para armazenar no blob
    """
    try:
        if not STORAGE_CONNECTION_STRING:
            raise Exception('STORAGE-CONNECTION-STRING não configurado')

        blob_service_client = BlobServiceClient.from_connection_string(STORAGE_CONNECTION_STRING)
        blob_client = blob_service_client.get_blob_client(container=CONTAINER_NAME, blob=filename)

        # Certifica-se de que o ponteiro está no início
        try:
            file.seek(0)
        except Exception:
            pass

        blob_client.upload_blob(file, overwrite=True)

        return blob_client.url
    except Exception as e:
        raise Exception(f"Erro ao fazer upload: {str(e)}")
