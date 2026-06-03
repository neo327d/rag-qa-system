"""
文档解析器：按文件类型抽取文本与页码信息，并提供通用切块工具。

支持的格式：PDF、DOCX、Markdown、XLSX。
"""
import pdfplumber
from docx import Document as DocxDocument
import uuid
import os


class DocumentParser:
    """无状态解析器：所有方法都是 ``@staticmethod``，无需实例化。"""

    @staticmethod
    def parse_pdf(file_path: str) -> list[dict]:
        """解析PDF，返回 ``[{"text": ..., "page": 页码}, ...]``。"""
        chunks = []
        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text and text.strip():
                    chunks.append({"text": text.strip(), "page": i})
        return chunks

    @staticmethod
    def parse_docx(file_path: str) -> list[dict]:
        """解析 DOCX，按段落返回文本（``page`` 固定为 0）。"""
        chunks = []
        doc = DocxDocument(file_path)
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                chunks.append({"text": text, "page": 0})
        return chunks

    @staticmethod
    def parse_markdown(file_path: str) -> list[dict]:
        """解析 MD 文件，按二级标题（``##``）切分。"""
        chunks = []
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        if content.strip():
            # 按 ## 标题分割，保留上下文
            sections = content.split("\n## ")
            for i, section in enumerate(sections):
                text = section.strip()
                if text:
                    chunks.append({"text": text, "page": i + 1})
        return chunks

    @staticmethod
    def parse_xlsx(file_path: str) -> list[dict]:
        """解析 XLSX，逐行拼接单元格文本，``page`` 表示行号。"""
        from openpyxl import load_workbook
        chunks = []
        wb = load_workbook(file_path, read_only=True, data_only=True)
        for ws in wb.worksheets:
            sheet_name = ws.title
            for row_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
                cells = [str(c).strip() for c in row if c is not None and str(c).strip()]
                if cells:
                    text = " | ".join(cells)
                    chunks.append({"text": f"[{sheet_name}] {text}", "page": row_idx})
        wb.close()
        return chunks

    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
        """按字符滑窗切分长文本，相邻块保留 ``overlap`` 字符重叠。

        Args:
            text: 原始文本。
            chunk_size: 单块最大字符数。
            overlap: 相邻块重叠字符数。

        Returns:
            切分后的文本块列表。
        """
        if not text:
            return []
        words = list(text)
        chunks = []
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk = "".join(words[start:end])
            if chunk.strip():
                chunks.append(chunk)
            start += chunk_size - overlap
            if start >= len(words):
                break
        return chunks
