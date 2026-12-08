import shutil
from pathlib import Path
import yaml
from langchain_text_splitters import MarkdownHeaderTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

KNOWLEDGE_BASE_DIR = Path("./knowledge_base")
CHROMA_DB_DIR = Path("./chroma_mevzuat_db")
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Markdown dosyasının başındaki YAML metadata bloğunu ve gövdeyi ayırır."""
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            raw_meta = yaml.safe_load(parts[1]) or {}
            clean_meta = {
                k: (", ".join(map(str, v)) if isinstance(v, list) else v)
                for k, v in raw_meta.items()
            }
            return clean_meta, parts[2].strip()
    return {}, text


def load_and_split_markdown(directory: Path):
    """Klasördeki tüm .md dosyalarını H2 başlıklarına göre parçalara (chunk) böler."""
    headers_to_split_on = [
        ("#", "ana_baslik"),
        ("##", "alt_baslik"),
    ]
    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=False,
    )

    all_chunks = []
    md_files = sorted(directory.glob("*.md"))

    if not md_files:
        raise FileNotFoundError(f"'{directory}' klasöründe .md dosyası bulunamadı.")

    for file_path in md_files:
        raw_text = file_path.read_text(encoding="utf-8")
        file_meta, body = parse_frontmatter(raw_text)
        file_meta["dosya"] = file_path.name

        chunks = splitter.split_text(body)
        for chunk in chunks:
            chunk.metadata.update(file_meta)
            all_chunks.append(chunk)

    return all_chunks


def main():
    print(f"📂 '{KNOWLEDGE_BASE_DIR}' taranıyor...")
    chunks = load_and_split_markdown(KNOWLEDGE_BASE_DIR)
    print(f"✂️  Toplam {len(chunks)} parça (chunk) oluşturuldu.")

    if CHROMA_DB_DIR.exists():
        shutil.rmtree(CHROMA_DB_DIR)
        print(f"🧹 Eski veritabanı temizlendi: {CHROMA_DB_DIR}")

    print(f"🧠 Embedding modeli yükleniyor: {EMBEDDING_MODEL} (ilk çalıştırmada indirilir)...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

    print(f"💾 ChromaDB'ye kaydediliyor: {CHROMA_DB_DIR}...")
    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(CHROMA_DB_DIR),
    )
    print("✅ İndeksleme tamamlandı! Artık 'streamlit run app.py' ile botu başlatabilirsiniz.")


if __name__ == "__main__":
    main()
