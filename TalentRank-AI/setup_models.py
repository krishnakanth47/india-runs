"""
TalentRank AI — One-time Model Setup Script
=============================================
Downloads the sentence transformer model to the local models/ directory.
Run this ONCE before using rank.py.
No internet access is needed after this step.

Usage:
    python setup_models.py
"""
import sys
from pathlib import Path


def download_model(model_name: str = "all-MiniLM-L6-v2", save_dir: str = "models") -> str:
    """
    Download and save a sentence transformer model locally.

    Args:
        model_name: HuggingFace model identifier.
        save_dir: Directory to save the model.

    Returns:
        Path where model was saved.
    """
    print(f"\n{'='*60}")
    print(f"TalentRank AI — Model Setup")
    print(f"{'='*60}")
    print(f"Downloading: {model_name}")
    print(f"Save location: {save_dir}/{model_name}")
    print("This is a ONE-TIME setup. After this, no internet is needed.\n")

    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        print("ERROR: sentence-transformers not installed.")
        print("Run: pip install sentence-transformers")
        return ""

    model_path = Path(save_dir) / model_name
    model_path.mkdir(parents=True, exist_ok=True)

    print(f"Downloading {model_name} (~80MB)...")
    try:
        model = SentenceTransformer(model_name)
        model.save(str(model_path))
        print(f"\nModel saved to: {model_path}")
        print(f"Model size: {sum(f.stat().st_size for f in model_path.rglob('*') if f.is_file()) / 1024 / 1024:.1f} MB")
    except Exception as e:
        print(f"ERROR downloading model: {e}")
        return ""

    return str(model_path)


def download_spacy_model() -> bool:
    """Download spaCy English model for NER."""
    print("\nDownloading spaCy en_core_web_sm...")
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "spacy", "download", "en_core_web_sm"],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            print("spaCy model downloaded successfully.")
            return True
        else:
            print(f"spaCy download warning: {result.stderr}")
            return False
    except Exception as e:
        print(f"Could not download spaCy model: {e}")
        print("JD parsing will fall back to regex-only mode.")
        return False


def verify_setup() -> bool:
    """Verify all models are available and working."""
    print("\n" + "="*60)
    print("Verifying Setup...")
    print("="*60)

    all_ok = True

    # Check sentence transformer
    try:
        from sentence_transformers import SentenceTransformer
        model_path = Path("models/all-MiniLM-L6-v2")
        if model_path.exists():
            model = SentenceTransformer(str(model_path))
            test_embedding = model.encode("test sentence")
            print(f"[OK] Sentence Transformer: all-MiniLM-L6-v2 ({len(test_embedding)}-dim)")
        else:
            print("[WARN] Sentence Transformer model not found. Will download on first use.")
            all_ok = False
    except Exception as e:
        print(f"[ERROR] Sentence Transformer: {e}")
        all_ok = False

    # Check spaCy
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print(f"[OK] spaCy: en_core_web_sm loaded")
    except Exception:
        print("[WARN] spaCy en_core_web_sm not available (using regex fallback)")

    # Check ijson
    try:
        import ijson
        print("[OK] ijson: available for memory-efficient streaming")
    except ImportError:
        print("[WARN] ijson not installed — streaming will use fallback mode")
        all_ok = False

    # Check python-docx
    try:
        import docx
        print("[OK] python-docx: DOCX parsing available")
    except ImportError:
        print("[ERROR] python-docx not installed — JD parsing will fail")
        all_ok = False

    print("="*60)
    if all_ok:
        print("Setup complete! Run: python rank.py")
    else:
        print("Some components missing. Run: pip install -r requirements.txt")
    print("="*60 + "\n")

    return all_ok


def setup_data_directory() -> None:
    """Create data/ symlink instructions and output/ directory."""
    Path("output").mkdir(exist_ok=True)
    Path("data").mkdir(exist_ok=True)
    data_readme = Path("data/README.md")
    if not data_readme.exists():
        data_readme.write_text(
            "# Data Directory\n\nPlace the following files here:\n\n"
            "- `candidates.jsonl` — Main candidate dataset\n"
            "- `job_description.docx` — Target job description\n"
            "- `sample_candidates.json` — Small sample for testing\n"
            "- `candidate_schema.json` — Schema reference\n\n"
            "These files are provided by the Redrob hackathon organizers.\n",
            encoding="utf-8"
        )
    print("[OK] data/ and output/ directories ready")


if __name__ == "__main__":
    print("\nTalentRank AI — Setup")
    print("=" * 60)

    # Setup directories
    setup_data_directory()

    # Download sentence transformer model
    model_path = download_model("all-MiniLM-L6-v2", "models")

    # Download spaCy model
    download_spacy_model()

    # Verify
    verify_setup()
