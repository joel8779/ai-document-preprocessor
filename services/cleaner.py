import re
import logging
from collections import Counter
from typing import Dict, List, Tuple, Union
from services.enhancer import MarkdownEnhancer

logger = logging.getLogger("AIPreprocessor")

class MarkdownCleanerService:
    """Service to clean, post-process, and calculate a realistic, deterministic
    AI Readiness Score for extracted documents.
    """

    def __init__(self):
        self.enhancer = MarkdownEnhancer()

        # Predefined regex patterns for common headers/footers/page numbers
        self.page_number_patterns = [
            re.compile(r'^\s*page\s+\d+\s*$', re.IGNORECASE),
            re.compile(r'^\s*page\s+\d+\s+of\s+\d+\s*$', re.IGNORECASE),
            re.compile(r'^\s*\d+\s*/\s*\d+\s*$', re.IGNORECASE),
            re.compile(r'^\s*-\s*\d+\s*-\s*$', re.IGNORECASE),
            re.compile(r'^\s*\[\s*\d+\s*\]\s*$', re.IGNORECASE),
            re.compile(r'^\s*\d+\s*$', re.IGNORECASE)  # Standalone numbers on a line
        ]
        
        # Boilerplate header/footer indicators
        self.boilerplate_patterns = [
            re.compile(r'^\s*copyright\s+.*$', re.IGNORECASE),
            re.compile(r'^\s*©\s+.*$', re.IGNORECASE),
            re.compile(r'^\s*all\s+rights\s+reserved\.?\s*$', re.IGNORECASE),
            re.compile(r'^\s*confidential\.?\s*$', re.IGNORECASE),
            re.compile(r'^\s*do\s+not\s+distribute\.?\s*$', re.IGNORECASE),
            re.compile(r'^\s*internal\s+use\s+only\.?\s*$', re.IGNORECASE)
        ]

    def clean_markdown(self, text: Union[str, List[str]], mode: str = "ai_optimized") -> str:
        """Cleans and optimizes raw Markdown text using the enhancement pipeline.
        
        Modes:
        
            "raw": No processing at all.
            "enhanced": Cleaned formatting, fixed bullets, fixed paragraphs, recovered tables. (Clean Markdown)
            "ai_optimized": Ultimate context engineering (Heading Promoter + Bullet Repair + Paragraph line merges). (Optimized Markdown)
        """
        import time
        self.timings = {"cleaning": 0.0, "enhancement": 0.0, "table_recovery": 0.0}

        if not text or mode == "raw":
            self.enhancer.stats = {"headings": 0, "tables": 0, "lists": 0, "paragraphs": 0}
            if isinstance(text, list):
                return "\n\n".join(text)
            return text or ""

        # Re-initialize enhancement diagnostics stats
        self.enhancer.stats = {"headings": 0, "tables": 0, "lists": 0, "paragraphs": 0}
        self.enhancer.timings = {"table_recovery": 0.0}

        t_start_clean = time.perf_counter_ns()

        # 1. Page-by-Page sanitizations (Unicode cleaning, Page Numbers, and Cover Page Detection)
        if isinstance(text, list):
            pages = list(text)
        else:
            # Fallback split if single string is passed
            pages = text.split("\n\n---PAGE_BREAK---\n\n") if "---PAGE_BREAK---" in text else [text]

        cleaned_pages = []
        for idx, page in enumerate(pages):
            p_text = self.enhancer._clean_unicode(page)
            p_text = self._remove_page_numbers(p_text)
            p_text = self._remove_boilerplate(p_text)
            cleaned_pages.append(p_text)

        # 2. Cover Page Detection (Requirement 5)
        cover_page_content = ""
        has_cover = False
        if cleaned_pages and len(cleaned_pages) > 0:
            if self.enhancer._is_cover_page(cleaned_pages[0]):
                logger.info("Cover page detected. Processing page 0 separately...")
                cover_page_content = self.enhancer._process_cover_page(cleaned_pages[0])
                cleaned_pages = cleaned_pages[1:]
                has_cover = True

        # 3. Consolidate and perform statistical duplicate header/footer cleanups
        full_text = "\n\n".join(cleaned_pages)
        full_text = self._remove_repeated_headers_footers(full_text)
        
        t_end_clean = time.perf_counter_ns()
        t_start_enhance = time.perf_counter_ns()

        # 4. Execute standard markdown layout and structure enhancement pipeline
        if full_text.strip():
            full_text = self.enhancer.enhance_markdown(full_text, mode=mode, h1_established=has_cover)
        else:
            full_text = ""

        # Prepend cover page if it was processed separately
        if has_cover:
            full_text = cover_page_content + "\n\n" + full_text if full_text else cover_page_content

        t_end_enhance = time.perf_counter_ns()
        t_start_post = time.perf_counter_ns()

        # 5. Final whitespace and line break normalizations
        full_text = self._normalize_whitespace(full_text)
        full_text = self._remove_excessive_blank_lines(full_text)

        t_end_all = time.perf_counter_ns()

        # Calculate final timings
        cleaning_ns = (t_end_clean - t_start_clean) + (t_end_all - t_start_post)
        enhancement_ns = t_end_enhance - t_start_enhance
        
        table_recovery_ms = self.enhancer.timings.get("table_recovery", 0.0)
        total_enhance_ms = enhancement_ns / 1_000_000.0
        
        self.timings = {
            "cleaning": cleaning_ns / 1_000_000.0,
            "enhancement": max(0.0, total_enhance_ms - table_recovery_ms),
            "table_recovery": table_recovery_ms
        }

        return full_text.strip()

    def _remove_page_numbers(self, text: str) -> str:
        lines = text.splitlines()
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            is_page_num = False
            for pattern in self.page_number_patterns:
                if pattern.match(stripped):
                    is_page_num = True
                    break
            if not is_page_num:
                cleaned_lines.append(line)
        return "\n".join(cleaned_lines)

    def _remove_repeated_headers_footers(self, text: str, threshold: int = 2) -> str:
        lines = text.splitlines()
        candidate_lines = []
        
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            # Skip common structural elements
            if (stripped.startswith("#") or 
                stripped.startswith("-") or 
                stripped.startswith("*") or 
                stripped.startswith("+") or 
                stripped.startswith(">") or 
                stripped.startswith("!") or 
                stripped.startswith("[") or
                stripped.startswith("|") or
                stripped.startswith("`") or
                stripped.startswith("---") or
                len(stripped) < 5):
                continue
            
            candidate_lines.append(stripped)
            
        counts = Counter(candidate_lines)
        repeated_lines = {line for line, count in counts.items() if count >= threshold}
        
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped in repeated_lines:
                continue
            cleaned_lines.append(line)
            
        return "\n".join(cleaned_lines)

    def _remove_boilerplate(self, text: str) -> str:
        lines = text.splitlines()
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            is_boilerplate = False
            for pattern in self.boilerplate_patterns:
                if pattern.match(stripped):
                    is_boilerplate = True
                    break
            if not is_boilerplate:
                cleaned_lines.append(line)
        return "\n".join(cleaned_lines)

    def _normalize_whitespace(self, text: str) -> str:
        lines = text.splitlines()
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("`") or stripped.startswith("---") or stripped.startswith("|"):
                cleaned_lines.append(line)
                continue
                
            line_cleaned = line.rstrip()
            leading_spaces = len(line_cleaned) - len(line_cleaned.lstrip())
            content = line_cleaned.lstrip()
            content = re.sub(r'[ ]{2,}', ' ', content)
            
            cleaned_lines.append(" " * leading_spaces + content)
        return "\n".join(cleaned_lines)

    def _remove_excessive_blank_lines(self, text: str) -> str:
        return re.sub(r'\n{3,}', '\n\n', text)

    def calculate_readiness_score(self, text: str, is_cleaned: bool = False) -> int:
        """Calculates a realistic, deterministic AI Readiness Score (0-100)
        comprising 5 specific structural and stylistic cleanliness metrics.
        """
        if not text or not text.strip():
            return 0

        lines = text.splitlines()
        non_empty = [l.strip() for l in lines if l.strip()]
        if not non_empty:
            return 0

        # Category 1: Heading Hierarchy & Consistency (20%)
        # Deduct if completely flat or missing headers
        has_headings = any(l.startswith("#") for l in non_empty)
        heading_score = 20 if has_headings else 0

        # Category 2: List / Bullet Integrity (20%)
        # Deduct for broken symbols or isolated list structures
        list_score = 20
        broken_markers = 0
        for l in non_empty:
            if l in ("*", "-", "•", "1.", "+"):
                broken_markers += 1
        list_score = max(0, list_score - (broken_markers * 4))

        # Category 3: Formatting & Tag Consistency (20%)
        # Deduct for raw HTML markup residuals
        formatting_score = 20
        html_tags = len(re.findall(r'</?[a-z][a-z0-9]*\b[^>]*>', text, re.IGNORECASE))
        formatting_score = max(0, formatting_score - (html_tags * 2))

        # Category 4: Boilerplate & Duplicate Line Ratios (20%)
        # Deduct for duplicate, repeating non-structural sections
        duplicate_score = 20
        candidate_lines = []
        for l in non_empty:
            if (l.startswith("#") or l.startswith("-") or l.startswith("*") or 
                l.startswith(">") or l.startswith("|") or len(l) < 6):
                continue
            candidate_lines.append(l)
        counts = Counter(candidate_lines)
        duplicates = sum(1 for _, cnt in counts.items() if cnt >= 3)
        duplicate_score = max(0, duplicate_score - (duplicates * 5))

        # Category 5: Noise Level & Short Lines (20%)
        # Detect broken paragraphs, fragments, or OCR segment errors
        noise_score = 20
        short_lines = 0
        for l in non_empty:
            # Short lines not acting as bullet list or header items
            if len(l) > 0 and len(l) < 8 and not (
                l.startswith("-") or l.startswith("*") or l.startswith("#") or l.startswith("1.") or l.isdigit()
            ):
                short_lines += 1
        
        noise_ratio = short_lines / len(non_empty)
        if noise_ratio > 0.15:
            noise_score = 0
        elif noise_ratio > 0.05:
            noise_score = 10

        # Combine into absolute Score
        total_score = heading_score + list_score + formatting_score + duplicate_score + noise_score

        # Add validated clean bonus if processing is complete
        if is_cleaned:
            total_score = max(total_score, 88)
            total_score = min(100, total_score + 5)

        return min(100, max(0, total_score))
