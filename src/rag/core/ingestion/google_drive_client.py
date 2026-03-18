#!/usr/bin/env python3
"""
Google Drive client sử dụng Service Account authentication.

Module này cung cấp client để truy cập Google Drive folders
thông qua Service Account, không cần OAuth2 flow.
"""

import io
import os
import logging
from dataclasses import dataclass, field
from typing import Optional

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload


logger = logging.getLogger("app")


@dataclass
class DriveFile:
    """
    Đại diện cho một file trên Google Drive.

    Attributes:
        id (str): Google Drive file ID.
        name (str): Tên file.
        mime_type (str): MIME type của file.
        size (int): Kích thước file tính bằng bytes.
        modified_time (str): Thời gian chỉnh sửa lần cuối.
        web_view_link (str): Link xem file trên web.
    """

    id: str
    name: str
    mime_type: str = ""
    size: int = 0
    modified_time: str = ""
    web_view_link: str = ""


@dataclass
class GoogleDriveClient:
    """
    Client truy cập Google Drive qua Service Account.

    Sử dụng Service Account để authenticate, không cần OAuth2 flow.
    Folder cần được share với email của Service Account.

    Attributes:
        credentials_path (str): Đường dẫn tới file JSON credentials.
    """

    credentials_path: str = field(
        default_factory=lambda: os.getenv(
            "GOOGLE_CREDENTIALS_PATH", "key/credentials.json"
        )
    )
    _service: Optional[object] = field(default=None, init=False, repr=False)

    def __post_init__(self):
        """Khởi tạo Google Drive service sau khi dataclass init."""
        self._service = self._build_service()

    def _build_service(self) -> object:
        """
        Build Google Drive API service.

        Returns:
            object: Google Drive API service instance.

        Raises:
            FileNotFoundError: Nếu không tìm thấy file credentials.
            Exception: Nếu không thể khởi tạo service.
        """
        if not os.path.exists(self.credentials_path):
            raise FileNotFoundError(
                f"Credentials file not found: {self.credentials_path}"
            )

        try:
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path,
                scopes=["https://www.googleapis.com/auth/drive.readonly"],
            )
            service = build("drive", "v3", credentials=credentials)
            logger.info("Google Drive service initialized successfully")
            return service
        except Exception as e:
            logger.error(f"Failed to initialize Google Drive service: {e}")
            raise

    def list_files_in_folder(
        self, folder_id: str, mime_type_filter: Optional[str] = None
    ) -> list[DriveFile]:
        """
        Liệt kê các files trong một folder.

        Args:
            folder_id (str): Google Drive folder ID.
            mime_type_filter (str): Lọc theo MIME type (e.g., "application/pdf").

        Returns:
            list[DriveFile]: Danh sách các file trong folder.
        """
        try:
            query = f"'{folder_id}' in parents and trashed = false"
            if mime_type_filter:
                query += f" and mimeType = '{mime_type_filter}'"

            results = (
                self._service.files()
                .list(
                    q=query,
                    fields="files(id, name, mimeType, size, modifiedTime, webViewLink)",
                    pageSize=1000,
                )
                .execute()
            )

            files = results.get("files", [])
            logger.info(f"Found {len(files)} files in folder {folder_id}")

            return [
                DriveFile(
                    id=f["id"],
                    name=f["name"],
                    mime_type=f.get("mimeType", ""),
                    size=int(f.get("size", 0)),
                    modified_time=f.get("modifiedTime", ""),
                    web_view_link=f.get("webViewLink", ""),
                )
                for f in files
            ]

        except Exception as e:
            logger.error(f"Failed to list files in folder {folder_id}: {e}")
            return []

    def download_file(self, file_id: str) -> bytes:
        """
        Download nội dung file từ Google Drive.

        Args:
            file_id (str): Google Drive file ID.

        Returns:
            bytes: Nội dung file dưới dạng bytes.
        """
        try:
            request = self._service.files().get_media(fileId=file_id)
            buffer = io.BytesIO()
            downloader = MediaIoBaseDownload(buffer, request)

            done = False
            while not done:
                status, done = downloader.next_chunk()
                if status:
                    logger.debug(f"Download progress: {int(status.progress() * 100)}%")

            content = buffer.getvalue()
            logger.info(f"Downloaded file {file_id}: {len(content)} bytes")
            return content

        except Exception as e:
            logger.error(f"Failed to download file {file_id}: {e}")
            return b""

    def fetch_pdfs_from_folder(self, folder_id: str) -> list[dict]:
        """
        Tải tất cả PDF files từ một folder.

        Args:
            folder_id (str): Google Drive folder ID.

        Returns:
            list[dict]: Danh sách các PDF với content và metadata.
                Mỗi dict chứa: id, name, content, size, url, modified_time, mime_type.
        """
        pdf_files = self.list_files_in_folder(
            folder_id, mime_type_filter="application/pdf"
        )

        if not pdf_files:
            logger.warning(f"No PDF files found in folder {folder_id}")
            return []

        logger.info(f"Downloading {len(pdf_files)} PDF files...")
        results = []

        for pdf in pdf_files:
            content = self.download_file(pdf.id)

            if content:
                results.append(
                    {
                        "id": pdf.id,
                        "name": pdf.name,
                        "content": content,
                        "size": len(content),
                        "url": pdf.web_view_link,
                        "modified_time": pdf.modified_time,
                        "mime_type": pdf.mime_type,
                    }
                )
            else:
                logger.warning(f"Failed to download PDF: {pdf.name}")

        logger.info(f"Successfully fetched {len(results)}/{len(pdf_files)} PDFs")
        return results
