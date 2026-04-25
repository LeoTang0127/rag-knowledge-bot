"""文件切塊邏輯 — 將長文本拆成保留語意的小段（chunk）。"""
from dataclasses import dataclass
from langchain_text_splitters import RecursiveCharacterTextSplitter


@dataclass
class Chunk:
    text: str
    index: int            # 在文件內的序號
    char_start: int       # 起始字元位置
    char_end: int         # 結束字元位置


def split_text(
    text: str,
    chunk_size: int = 800,
    chunk_overlap: int = 100,
) -> list[Chunk]:
    """
    使用 LangChain 的 RecursiveCharacterTextSplitter，
    優先在 \\n\\n、\\n、句號、空白處切，避免在語意中斷處切開。
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?", " ", ""],
    )
    pieces = splitter.split_text(text)

    # 還原起訖位置（簡化：以累計長度近似）
    chunks: list[Chunk] = []
    cursor = 0
    for i, piece in enumerate(pieces):
        start = text.find(piece, cursor)
        if start == -1:
            start = cursor
        end = start + len(piece)
        chunks.append(Chunk(text=piece, index=i, char_start=start, char_end=end))
        cursor = end - chunk_overlap  # 因 overlap，下個搜尋起點往前一點
        if cursor < 0:
            cursor = 0

    return chunks
