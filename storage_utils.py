import os
from azure.storage.blob import BlobServiceClient

blob_conn_str = os.getenv("AZURE_BLOB_CONNECTION_STRING")
container_name = os.getenv("AZURE_BLOB_CONTAINER")

def save_to_blob(blob_path, content):
    blob_service = BlobServiceClient.from_connection_string(blob_conn_str)
    blob_client = blob_service.get_container_client(container_name).get_blob_client(blob_path)
    if isinstance(content, str):
        content = content.encode("utf-8")
    blob_client.upload_blob(content, overwrite=True)

def get_blob_content(blob_path):
    blob_service = BlobServiceClient.from_connection_string(blob_conn_str)
    blob_client = blob_service.get_container_client(container_name).get_blob_client(blob_path)
    downloader = blob_client.download_blob()
    return downloader.readall().decode("utf-8")
