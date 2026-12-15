"""
Document Assistant Service for CHASE.
Reads, extracts text, summarizes, and organizes PDF, DOCX, XLSX, CSV, and TXT files.
"""
import os
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional
import pypdf
import docx
import openpyxl
import pandas as pd

from app.security.permissions import is_path_permitted

class DocumentService:
    @staticmethod
    def read_document_content(file_path: str) -> Dict[str, Any]:
        """
        Parses and extracts full text content and metadata from supported document formats:
        PDF, DOCX, XLSX, CSV, TXT, MD, JSON.
        """
        p = Path(file_path)
        permitted, reason = is_path_permitted(p)
        if not permitted:
            return {"success": False, "message": reason}

        if not p.exists() or not p.is_file():
            return {"success": False, "message": f"File '{p.name}' not found."}

        ext = p.suffix.lower()
        content = ""
        meta = {
            "filename": p.name,
            "extension": ext,
            "size_kb": round(p.stat().st_size / 1024, 2),
            "pages_or_rows": 0
        }

        try:
            if ext == ".pdf":
                reader = pypdf.PdfReader(str(p))
                meta["pages_or_rows"] = len(reader.pages)
                pages_text = []
                for idx, page in enumerate(reader.pages):
                    txt = page.extract_text() or ""
                    pages_text.append(f"--- Page {idx+1} ---\n{txt}")
                content = "\n".join(pages_text)

            elif ext == ".docx":
                doc = docx.Document(str(p))
                paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
                meta["pages_or_rows"] = len(paragraphs)
                content = "\n\n".join(paragraphs)

            elif ext == ".xlsx":
                wb = openpyxl.load_workbook(str(p), data_only=True)
                sheets_text = []
                total_rows = 0
                for sheetname in wb.sheetnames:
                    sheet = wb[sheetname]
                    sheets_text.append(f"### Sheet: {sheetname}")
                    for row in sheet.iter_rows(values_only=True):
                        row_vals = [str(cell) if cell is not None else "" for cell in row]
                        if any(row_vals):
                            total_rows += 1
                            sheets_text.append(" | ".join(row_vals))
                meta["pages_or_rows"] = total_rows
                content = "\n".join(sheets_text)

            elif ext == ".csv":
                df = pd.read_csv(str(p), encoding="utf-8", errors="replace")
                meta["pages_or_rows"] = len(df)
                content = f"Columns: {', '.join(df.columns)}\n\nPreview (Top 50 rows):\n" + df.head(50).to_string()

            elif ext in [".txt", ".md", ".json", ".py", ".js", ".ts", ".html", ".css", ".log"]:
                content = p.read_text(encoding="utf-8", errors="replace")
                meta["pages_or_rows"] = len(content.splitlines())

            else:
                return {
                    "success": False,
                    "message": f"Unsupported file format '{ext}'. Supported: PDF, DOCX, XLSX, CSV, TXT, MD, JSON"
                }

            # Generate local extractive summary
            summary = DocumentService.generate_extractive_summary(content, meta)

            return {
                "success": True,
                "metadata": meta,
                "content": content,
                "summary": summary
            }

        except Exception as e:
            return {"success": False, "message": f"Failed to read document: {str(e)}"}

    @staticmethod
    def generate_extractive_summary(text: str, meta: Dict[str, Any]) -> Dict[str, Any]:
        """Generates structured local summary: word count, key sentences, and takeaways."""
        words = text.split()
        total_words = len(words)
        paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 30]

        # Extract first 3-5 salient paragraphs or sentences
        key_excerpts = paragraphs[:4] if paragraphs else [text[:400]]

        return {
            "total_words": total_words,
            "character_count": len(text),
            "estimated_read_time_min": max(1, round(total_words / 200)),
            "key_excerpts": key_excerpts,
            "executive_summary": f"Document '{meta.get('filename')}' contains {total_words:,} words across {meta.get('pages_or_rows')} sections/pages. "
                                 f"Extracted key contents highlight core data points, structured entries, and actionable notes."
        }

    @staticmethod
    def organize_directory(folder_path: str) -> Dict[str, Any]:
        """
        Organizes files in user-selected directory into categorized folders:
        Documents, Spreadsheets, Images, Archives, Code, Other.
        """
        p = Path(folder_path)
        permitted, reason = is_path_permitted(p)
        if not permitted:
            return {"success": False, "message": reason}

        if not p.exists() or not p.is_dir():
            return {"success": False, "message": f"Directory '{p.name}' does not exist."}

        category_map = {
            "Documents": [".pdf", ".docx", ".doc", ".txt", ".rtf", ".odt", ".md"],
            "Spreadsheets": [".xlsx", ".xls", ".csv", ".tsv"],
            "Images": [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".svg", ".webp"],
            "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
            "Code": [".py", ".js", ".ts", ".html", ".css", ".json", ".rs", ".cpp", ".java"]
        }

        moved_count = 0
        categories_used = set()

        for item in list(p.iterdir()):
            if item.is_file():
                ext = item.suffix.lower()
                target_category = "Other"
                for cat, exts in category_map.items():
                    if ext in exts:
                        target_category = cat
                        break
                
                cat_dir = p / target_category
                cat_dir.mkdir(parents=True, exist_ok=True)
                categories_used.add(target_category)

                dest_file = cat_dir / item.name
                # Avoid collision
                if not dest_file.exists():
                    shutil.move(str(item), str(dest_file))
                    moved_count += 1

        return {
            "success": True,
            "moved_count": moved_count,
            "categories": list(categories_used),
            "message": f"Successfully organized {moved_count} files into {len(categories_used)} categories."
        }

